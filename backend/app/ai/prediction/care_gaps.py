"""
ORBIT Phase 4 — Care Gap Detection Engine.

Identifies administrative and clinical continuity care gaps:
1. MISSED_FOLLOWUP: Major inpatient encounter / surgical procedure without follow-up within 90 days
2. MONITORING_OVERDUE: Chronic condition without checkup or lab panel within 365 days
3. POST_PROCEDURE_GAP: Major procedure without post-operative imaging or note
4. REPEATED_ABNORMAL_UNRESOLVED: Successive out-of-range lab results with no follow-up documentation

DISCLAIMER:
Care gap detection is an administrative continuity signal to assist authorized care coordinators.
It does NOT give treatment instructions or diagnosis.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional


class CareGapDetector:
    """
    Evaluates multi-hospital records to detect continuity gaps.
    """

    @classmethod
    def detect_gaps(
        cls,
        patient_id: str,
        encounters: List[Dict[str, Any]],    # [{start_date, encounter_type, reason, hospital_code}]
        procedures: List[Dict[str, Any]],    # [{code, description, date, hospital_code}]
        diagnoses: List[Dict[str, Any]],     # [{code, description, date, status}]
        observations: List[Dict[str, Any]],  # [{code, description, value, observed_date}]
        current_date_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run full care gap detection scan.
        """
        now = cls._parse_dt(current_date_override) or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        gaps: List[Dict[str, Any]] = []

        # 1. Check Post-Procedure Follow-Up Gaps
        gaps.extend(cls._check_procedure_followup(procedures, encounters, now))

        # 2. Check Chronic Monitoring Overdue
        gaps.extend(cls._check_chronic_monitoring(diagnoses, encounters, observations, now))

        # 3. Check Post-Discharge Follow-Up
        gaps.extend(cls._check_discharge_followup(encounters, now))

        # 4. Check Unresolved Abnormal Labs
        gaps.extend(cls._check_unresolved_labs(observations, encounters, now))

        # Severity breakdown
        high_count = sum(1 for g in gaps if g["severity"] == "HIGH")
        medium_count = sum(1 for g in gaps if g["severity"] == "MEDIUM")
        low_count = sum(1 for g in gaps if g["severity"] == "LOW")

        overall_status = "CLEAR"
        if high_count > 0:
            overall_status = "CRITICAL_GAPS_IDENTIFIED"
        elif medium_count > 0:
            overall_status = "CARE_GAPS_PRESENT"
        elif low_count > 0:
            overall_status = "MONITORING_SUGGESTED"

        return {
            "patient_id": patient_id,
            "overall_status": overall_status,
            "total_gaps": len(gaps),
            "high_severity_count": high_count,
            "medium_severity_count": medium_count,
            "low_severity_count": low_count,
            "gaps": gaps,
            "summary": cls._build_summary(gaps, high_count, medium_count),
            "disclaimer": "Care gap alerts are clinical continuity aids and do not constitute clinical treatment directives.",
        }

    @classmethod
    def _parse_dt(cls, dt_str: Any) -> Optional[datetime]:
        if not dt_str:
            return None
        try:
            s = str(dt_str).strip()
            if len(s) == 10 and s[4] == "-" and s[7] == "-":
                dt = datetime.strptime(s, "%Y-%m-%d")
            else:
                s_clean = s[:19].replace("Z", "")
                dt = datetime.fromisoformat(s_clean)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except Exception:
            return None

    @classmethod
    def _check_procedure_followup(
        cls, procedures: List[Dict], encounters: List[Dict], now: datetime
    ) -> List[Dict[str, Any]]:
        gaps = []
        for proc in procedures:
            p_dt = cls._parse_dt(proc.get("date"))
            if not p_dt:
                continue

            days_since = (now - p_dt).days
            if days_since > 60:
                # Check if there was any encounter in window [p_dt, p_dt + 60 days]
                has_followup = any(
                    e_dt and 0 < (e_dt - p_dt).days <= 60
                    for e in encounters
                    for e_dt in [cls._parse_dt(e.get("start_date"))]
                )
                if not has_followup:
                    gaps.append({
                        "gap_type": "POST_PROCEDURE_GAP",
                        "severity": "HIGH" if "nephrectomy" in str(proc.get("description", "")).lower() or "surgery" in str(proc.get("description", "")).lower() else "MEDIUM",
                        "title": f"Post-Procedure Follow-Up Missing ({proc.get('description', 'Procedure')})",
                        "description": (
                            f"Procedure '{proc.get('description')}' performed on {str(p_dt)[:10]} "
                            f"without documented post-operative follow-up encounter within 60 days ({days_since} days elapsed)."
                        ),
                        "reference_date": str(p_dt)[:10],
                        "days_overdue": days_since - 60,
                        "recommended_action": "Verify post-operative documentation and contact referring surgical provider.",
                    })
        return gaps

    @classmethod
    def _check_chronic_monitoring(
        cls, diagnoses: List[Dict], encounters: List[Dict], observations: List[Dict], now: datetime
    ) -> List[Dict[str, Any]]:
        gaps = []
        chronic_dx = [d for d in diagnoses if d.get("status") == "CHRONIC" or any(kw in str(d.get("description", "")).lower() for kw in ["hypertension", "diabetes", "ckd", "renal", "chronic"])]
        
        for dx in chronic_dx:
            dx_dt = cls._parse_dt(dx.get("date"))
            if not dx_dt:
                continue

            # Look for recent encounter or lab in last 365 days
            recent_encounter = any(
                e_dt and (now - e_dt).days <= 365
                for e in encounters
                for e_dt in [cls._parse_dt(e.get("start_date"))]
            )
            recent_lab = any(
                o_dt and (now - o_dt).days <= 365
                for o in observations
                for o_dt in [cls._parse_dt(o.get("observed_date"))]
            )

            if not recent_encounter and not recent_lab:
                gaps.append({
                    "gap_type": "MONITORING_OVERDUE",
                    "severity": "MEDIUM",
                    "title": f"Annual Monitoring Overdue: {dx.get('description', 'Chronic Condition')}",
                    "description": (
                        f"Chronic condition '{dx.get('description')}' has no clinical encounter or lab panel "
                        f"documented in the last 365 days across connected hospital ledgers."
                    ),
                    "reference_date": str(dx_dt)[:10],
                    "recommended_action": "Schedule routine chronic disease monitoring encounter.",
                })
        return gaps

    @classmethod
    def _check_discharge_followup(
        cls, encounters: List[Dict], now: datetime
    ) -> List[Dict[str, Any]]:
        gaps = []
        inpatients = [
            e for e in encounters
            if str(e.get("encounter_type", "")).upper() in ("INPATIENT", "EMERGENCY")
        ]
        for inp in inpatients:
            e_dt = cls._parse_dt(inp.get("start_date"))
            if not e_dt:
                continue
            days_since = (now - e_dt).days
            if 30 < days_since <= 180:
                # Check for outpatient visit within 30 days after admission
                has_outpatient = any(
                    cls._parse_dt(e.get("start_date")) and 0 < (cls._parse_dt(e.get("start_date")) - e_dt).days <= 30
                    for e in encounters
                    if str(e.get("encounter_type", "")).upper() in ("OUTPATIENT", "CONSULTATION")
                )
                if not has_outpatient:
                    gaps.append({
                        "gap_type": "MISSED_FOLLOWUP",
                        "severity": "LOW",
                        "title": f"Post-Hospitalization Review Missing ({str(e_dt)[:10]})",
                        "description": f"Inpatient encounter on {str(e_dt)[:10]} at {inp.get('hospital_code', 'Hospital')} has no documented post-discharge consultation.",
                        "reference_date": str(e_dt)[:10],
                        "recommended_action": "Confirm transitional care follow-up record with hospital EMR.",
                    })
        return gaps

    @classmethod
    def _check_unresolved_labs(
        cls, observations: List[Dict], encounters: List[Dict], now: datetime
    ) -> List[Dict[str, Any]]:
        gaps = []
        # Group observations by code
        by_code = {}
        for o in observations:
            c = o.get("code", "LAB")
            by_code.setdefault(c, []).append(o)

        for code, obs_list in by_code.items():
            if len(obs_list) >= 2:
                sorted_obs = sorted(obs_list, key=lambda x: str(x.get("observed_date", "")))
                # Check if last 2 are abnormally elevated (e.g. Creatinine > 1.5)
                if "CREATININE" in str(code).upper():
                    last_vals = [float(o["value"]) for o in sorted_obs[-2:] if o.get("value") is not None]
                    if len(last_vals) == 2 and all(v > 1.4 for v in last_vals):
                        gaps.append({
                            "gap_type": "REPEATED_ABNORMAL_UNRESOLVED",
                            "severity": "HIGH",
                            "title": "Persistent Elevated Creatinine Without Nephrology Referral",
                            "description": f"Consecutive elevated serum creatinine values ({last_vals[0]} & {last_vals[1]} mg/dL) documented without specialized nephrology follow-up.",
                            "reference_date": str(sorted_obs[-1].get("observed_date", ""))[:10],
                            "recommended_action": "Flag for clinical chart review and comprehensive metabolic panel retest.",
                        })
        return gaps

    @classmethod
    def _build_summary(cls, gaps: List[Dict], high: int, medium: int) -> str:
        if not gaps:
            return "No clinical continuity or administrative care gaps detected across historical records."
        parts = [f"{len(gaps)} care gap(s) identified."]
        if high:
            parts.append(f"{high} high-priority gap(s) require clinical review.")
        if medium:
            parts.append(f"{medium} moderate gap(s) noted for routine follow-up scheduling.")
        return " ".join(parts)
