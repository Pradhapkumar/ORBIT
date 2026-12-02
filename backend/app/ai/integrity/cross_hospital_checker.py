"""
ORBIT Phase 3 — Cross-Hospital Integrity Engine
================================================
Detects real-time contradictions, conflicts, and data quality issues
across multiple hospital records for the same patient.

Findings:
  - ORGAN_STATUS_CONFLICT     : same organ reported as both PRESENT and ABSENT
  - PROCEDURE_WITHOUT_CONSENT : surgical procedure recorded without consent
  - UNEXPLAINED_TEMPORAL_GAP  : >180 days gap in care with organ status change
  - DUPLICATE_ENCOUNTER       : overlapping encounters at different hospitals
  - IDENTITY_INCONSISTENCY    : conflicting patient demographic data
"""
from __future__ import annotations

import datetime
from typing import Any, Dict, List, Optional


class CrossHospitalIntegrityEngine:
    """
    Stateless engine. All methods accept serializable dictionaries so
    the engine can run independently of the DB session (testable, fast).
    """

    ORGAN_CONFLICT_GAP_DAYS = 30    # Two status reports within this window trigger conflict
    LARGE_TEMPORAL_GAP_DAYS = 180   # Gap that triggers unexplained-gap flag

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @classmethod
    def full_integrity_check(
        cls,
        patient_data: Dict[str, Any],
        organ_events: List[Dict[str, Any]],  # {organ, status, event_date, hospital_code}
        encounters: List[Dict[str, Any]],    # {start_date, end_date, hospital_code}
        procedures: List[Dict[str, Any]],    # {code, description, date, hospital_code}
        consents: List[Dict[str, Any]],      # {purpose, status, granted_at, expires_at}
        demographic_records: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        findings: List[Dict] = []

        findings.extend(cls._check_organ_conflicts(organ_events))
        findings.extend(cls._check_procedure_consent(procedures, consents))
        findings.extend(cls._check_temporal_gaps(organ_events))
        findings.extend(cls._check_duplicate_encounters(encounters))
        if demographic_records:
            findings.extend(cls._check_identity_inconsistency(demographic_records))

        critical = [f for f in findings if f["severity"] == "CRITICAL"]
        warnings  = [f for f in findings if f["severity"] == "WARNING"]
        info      = [f for f in findings if f["severity"] == "INFO"]

        overall = (
            "CRITICAL" if critical
            else "WARNING" if warnings
            else "CLEAR"
        )

        return {
            "patient_id": patient_data.get("patient_id", ""),
            "overall_integrity": overall,
            "total_findings": len(findings),
            "critical_count": len(critical),
            "warning_count": len(warnings),
            "info_count": len(info),
            "findings": findings,
            "summary": cls._generate_summary(findings, overall),
        }

    # ------------------------------------------------------------------
    # Check: Organ Status Conflicts
    # ------------------------------------------------------------------

    @classmethod
    def _check_organ_conflicts(
        cls, organ_events: List[Dict[str, Any]]
    ) -> List[Dict]:
        findings: List[Dict] = []

        # Group by organ
        by_organ: Dict[str, List[Dict]] = {}
        for ev in organ_events:
            organ = ev.get("organ", "UNKNOWN")
            by_organ.setdefault(organ, []).append(ev)

        for organ, events in by_organ.items():
            # Sort chronologically
            try:
                events.sort(key=lambda e: datetime.date.fromisoformat(e["event_date"]))
            except Exception:
                continue

            for i in range(len(events)):
                for j in range(i + 1, len(events)):
                    ev_a = events[i]
                    ev_b = events[j]
                    status_a = ev_a.get("status", "")
                    status_b = ev_b.get("status", "")
                    hosp_a = ev_a.get("hospital_code", "H1")
                    hosp_b = ev_b.get("hospital_code", "H2")

                    if hosp_a == hosp_b:
                        continue  # Same hospital — not a cross-hospital conflict

                    try:
                        date_a = datetime.date.fromisoformat(ev_a["event_date"])
                        date_b = datetime.date.fromisoformat(ev_b["event_date"])
                        gap_days = abs((date_b - date_a).days)
                    except Exception:
                        continue

                    if gap_days <= cls.ORGAN_CONFLICT_GAP_DAYS:
                        # Simultaneous contradictory reports
                        if {status_a, status_b} in [
                            {"PRESENT", "ABSENT"},
                            {"PRESENT", "TRANSPLANTED"},
                            {"ABSENT", "POST_OPERATIVE"},
                        ]:
                            findings.append({
                                "finding_type": "ORGAN_STATUS_CONFLICT",
                                "severity": "CRITICAL",
                                "organ": organ,
                                "description": (
                                    f"{organ.replace('_', ' ')} reported as '{status_a}' at "
                                    f"{hosp_a} and '{status_b}' at {hosp_b} within "
                                    f"{gap_days} days."
                                ),
                                "hospitals": [hosp_a, hosp_b],
                                "dates": [ev_a["event_date"], ev_b["event_date"]],
                                "recommendation": (
                                    "Request operative reports from both hospitals for reconciliation."
                                ),
                            })
        return findings

    # ------------------------------------------------------------------
    # Check: Procedure Without Consent
    # ------------------------------------------------------------------

    @classmethod
    def _check_procedure_consent(
        cls,
        procedures: List[Dict[str, Any]],
        consents: List[Dict[str, Any]],
    ) -> List[Dict]:
        findings: List[Dict] = []

        # Surgical procedure keywords that require consent
        SURGICAL_KEYWORDS = [
            "nephrectomy", "hepatectomy", "transplant",
            "resection", "explant", "removal", "excision",
            "ablation", "pancreatectomy"
        ]

        granted_consents = [
            c for c in consents
            if c.get("status") in ("GRANTED",)
        ]

        for proc in procedures:
            desc = (proc.get("description") or "").lower()
            code = (proc.get("code") or "").upper()
            is_surgical = any(kw in desc for kw in SURGICAL_KEYWORDS)
            if not is_surgical:
                continue

            # Check if any granted consent covers this procedure
            proc_date_str = proc.get("date", proc.get("procedure_date", ""))
            try:
                proc_date = datetime.date.fromisoformat(proc_date_str)
            except Exception:
                proc_date = None

            has_consent = False
            for c in granted_consents:
                c_purpose = (c.get("purpose") or "").lower()
                if any(kw in c_purpose for kw in SURGICAL_KEYWORDS):
                    if proc_date:
                        try:
                            expires = datetime.date.fromisoformat(
                                (c.get("expires_at") or "")[:10]
                            )
                            granted = datetime.date.fromisoformat(
                                (c.get("granted_at") or "")[:10]
                            )
                            if granted <= proc_date <= expires:
                                has_consent = True
                                break
                        except Exception:
                            has_consent = True  # Can't verify dates — give benefit of doubt
                            break
                    else:
                        has_consent = True
                        break

            if not has_consent:
                findings.append({
                    "finding_type": "PROCEDURE_WITHOUT_CONSENT",
                    "severity": "CRITICAL",
                    "procedure": proc.get("description", code),
                    "code": code,
                    "date": proc_date_str,
                    "description": (
                        f"Surgical procedure '{proc.get('description', code)}' "
                        f"on {proc_date_str} has no matching active patient consent."
                    ),
                    "recommendation": (
                        "Obtain signed surgical consent form and cross-reference "
                        "with hospital operative records."
                    ),
                })
        return findings

    # ------------------------------------------------------------------
    # Check: Unexplained Temporal Gaps
    # ------------------------------------------------------------------

    @classmethod
    def _check_temporal_gaps(
        cls, organ_events: List[Dict[str, Any]]
    ) -> List[Dict]:
        findings: List[Dict] = []

        by_organ: Dict[str, List[Dict]] = {}
        for ev in organ_events:
            organ = ev.get("organ", "UNKNOWN")
            by_organ.setdefault(organ, []).append(ev)

        for organ, events in by_organ.items():
            try:
                events.sort(key=lambda e: datetime.date.fromisoformat(e["event_date"]))
            except Exception:
                continue

            for i in range(1, len(events)):
                ev_prev = events[i - 1]
                ev_curr = events[i]
                try:
                    d_prev = datetime.date.fromisoformat(ev_prev["event_date"])
                    d_curr = datetime.date.fromisoformat(ev_curr["event_date"])
                    gap = (d_curr - d_prev).days
                except Exception:
                    continue

                # If status changed AND there's a large gap
                if (
                    gap >= cls.LARGE_TEMPORAL_GAP_DAYS
                    and ev_prev.get("status") != ev_curr.get("status")
                ):
                    findings.append({
                        "finding_type": "UNEXPLAINED_TEMPORAL_GAP",
                        "severity": "WARNING",
                        "organ": organ,
                        "gap_days": gap,
                        "status_from": ev_prev.get("status"),
                        "status_to": ev_curr.get("status"),
                        "description": (
                            f"{organ.replace('_', ' ')}: {gap}-day gap with status change "
                            f"from '{ev_prev.get('status')}' to '{ev_curr.get('status')}' "
                            f"({ev_prev['event_date']} → {ev_curr['event_date']})."
                        ),
                        "recommendation": (
                            "Request discharge summaries for the gap period from all treating hospitals."
                        ),
                    })
        return findings

    # ------------------------------------------------------------------
    # Check: Duplicate Encounters
    # ------------------------------------------------------------------

    @classmethod
    def _check_duplicate_encounters(
        cls, encounters: List[Dict[str, Any]]
    ) -> List[Dict]:
        findings: List[Dict] = []

        # Check for overlapping date ranges at different hospitals
        for i in range(len(encounters)):
            for j in range(i + 1, len(encounters)):
                ea = encounters[i]
                eb = encounters[j]
                if ea.get("hospital_code") == eb.get("hospital_code"):
                    continue
                try:
                    a_start = datetime.date.fromisoformat(ea["start_date"][:10])
                    a_end = datetime.date.fromisoformat((ea.get("end_date") or ea["start_date"])[:10])
                    b_start = datetime.date.fromisoformat(eb["start_date"][:10])
                    b_end = datetime.date.fromisoformat((eb.get("end_date") or eb["start_date"])[:10])
                except Exception:
                    continue

                # Overlap check: A starts before B ends AND B starts before A ends
                if a_start <= b_end and b_start <= a_end:
                    findings.append({
                        "finding_type": "DUPLICATE_ENCOUNTER",
                        "severity": "WARNING",
                        "hospitals": [ea.get("hospital_code"), eb.get("hospital_code")],
                        "dates": [ea["start_date"], eb["start_date"]],
                        "description": (
                            f"Overlapping hospital encounters at "
                            f"{ea.get('hospital_code')} and {eb.get('hospital_code')} "
                            f"({ea['start_date']} / {eb['start_date']})."
                        ),
                        "recommendation": (
                            "Verify patient could physically be present at both locations."
                        ),
                    })
        return findings

    # ------------------------------------------------------------------
    # Check: Identity Inconsistency
    # ------------------------------------------------------------------

    @classmethod
    def _check_identity_inconsistency(
        cls, records: List[Dict[str, Any]]
    ) -> List[Dict]:
        findings: List[Dict] = []
        if len(records) < 2:
            return findings

        ref = records[0]
        FIELDS = ["date_of_birth", "blood_group", "gender"]

        for rec in records[1:]:
            for field in FIELDS:
                val_ref = str(ref.get(field, "")).strip().upper()
                val_rec = str(rec.get(field, "")).strip().upper()
                if val_ref and val_rec and val_ref != val_rec:
                    findings.append({
                        "finding_type": "IDENTITY_INCONSISTENCY",
                        "severity": "CRITICAL",
                        "field": field,
                        "hospitals": [ref.get("hospital_code", "H1"), rec.get("hospital_code", "H2")],
                        "values": [val_ref, val_rec],
                        "description": (
                            f"Patient demographic mismatch in field '{field}': "
                            f"'{val_ref}' vs '{val_rec}' across hospitals."
                        ),
                        "recommendation": (
                            "Verify patient identity document and reconcile hospital records."
                        ),
                    })
        return findings

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    @classmethod
    def _generate_summary(
        cls, findings: List[Dict], overall: str
    ) -> str:
        if overall == "CLEAR":
            return "No cross-hospital integrity issues detected. All records are consistent."
        critical = [f for f in findings if f["severity"] == "CRITICAL"]
        warnings  = [f for f in findings if f["severity"] == "WARNING"]
        parts = []
        if critical:
            types = list({f["finding_type"] for f in critical})
            parts.append(f"{len(critical)} critical issue(s) ({', '.join(types)})")
        if warnings:
            types = list({f["finding_type"] for f in warnings})
            parts.append(f"{len(warnings)} warning(s) ({', '.join(types)})")
        return "Cross-hospital integrity check detected: " + "; ".join(parts) + "."
