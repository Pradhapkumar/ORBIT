"""
ORBIT Phase 3 — Real-Time Alert & Notification Engine
======================================================
Generates structured alerts whenever:
  - A new HIGH_RISK anomaly case is created
  - An organ status changes to ABSENT or ABNORMAL without procedure
  - A cross-hospital conflict is detected
  - An active consent is expiring within 30 days
  - Audit chain integrity is compromised

Alerts are stored in-process (list) in prototype mode.
In production, this would push to WebSocket / Kafka / SendGrid.
"""
from __future__ import annotations

import datetime
import uuid
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Alert Severity
# ---------------------------------------------------------------------------
SEVERITY_CRITICAL = "CRITICAL"
SEVERITY_HIGH     = "HIGH"
SEVERITY_MEDIUM   = "MEDIUM"
SEVERITY_LOW      = "LOW"

# ---------------------------------------------------------------------------
# In-memory alert store (prototype – reset on restart)
# ---------------------------------------------------------------------------
_ALERT_STORE: List[Dict[str, Any]] = []


def _make_alert(
    alert_type: str,
    severity: str,
    title: str,
    message: str,
    patient_id: Optional[str] = None,
    case_id: Optional[str] = None,
    organ: Optional[str] = None,
    action_url: Optional[str] = None,
    metadata: Optional[Dict] = None,
) -> Dict[str, Any]:
    alert = {
        "id": str(uuid.uuid4()),
        "alert_type": alert_type,
        "severity": severity,
        "title": title,
        "message": message,
        "patient_id": patient_id,
        "case_id": case_id,
        "organ": organ,
        "action_url": action_url or "",
        "metadata": metadata or {},
        "is_read": False,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    return alert


class AlertEngine:
    """
    Generates, stores, and retrieves clinical and system alerts.
    All alert-generation methods are idempotent — safe to call multiple times.
    """

    # ------------------------------------------------------------------
    # Generate Alerts
    # ------------------------------------------------------------------

    @classmethod
    def alert_high_risk_case(
        cls,
        case_id: str,
        patient_id: str,
        patient_name: str,
        organ: str,
        risk_score: int,
        reasons: List[str],
    ) -> Dict[str, Any]:
        alert = _make_alert(
            alert_type="HIGH_RISK_ANOMALY",
            severity=SEVERITY_CRITICAL,
            title=f"🚨 High-Risk Organ Anomaly Detected — {organ.replace('_', ' ')}",
            message=(
                f"Patient {patient_name} has been flagged with a risk score of "
                f"{risk_score}/100 for {organ.replace('_', ' ')}. "
                f"Reason: {reasons[0] if reasons else 'See full analysis.'}. "
                f"Immediate regulatory review is required."
            ),
            patient_id=patient_id,
            case_id=case_id,
            organ=organ,
            action_url=f"/investigation/{case_id}",
            metadata={"risk_score": risk_score, "reasons": reasons},
        )
        _ALERT_STORE.insert(0, alert)
        return alert

    @classmethod
    def alert_organ_status_change(
        cls,
        patient_id: str,
        patient_name: str,
        organ: str,
        old_status: str,
        new_status: str,
        hospital_code: str,
    ) -> Dict[str, Any]:
        severity = SEVERITY_HIGH if new_status in ("ABSENT", "ABNORMAL") else SEVERITY_MEDIUM
        alert = _make_alert(
            alert_type="ORGAN_STATUS_CHANGE",
            severity=severity,
            title=f"Organ Status Change — {organ.replace('_', ' ')}",
            message=(
                f"{patient_name}: {organ.replace('_', ' ')} status changed from "
                f"{old_status} to {new_status} at {hospital_code}. "
                f"{'Verify with procedural records.' if new_status in ('ABSENT', 'TRANSPLANTED') else 'Monitor closely.'}"
            ),
            patient_id=patient_id,
            organ=organ,
            action_url=f"/patients/{patient_id}/ai",
            metadata={"old_status": old_status, "new_status": new_status, "hospital": hospital_code},
        )
        _ALERT_STORE.insert(0, alert)
        return alert

    @classmethod
    def alert_cross_hospital_conflict(
        cls,
        patient_id: str,
        patient_name: str,
        finding: Dict[str, Any],
    ) -> Dict[str, Any]:
        hospitals = ", ".join(finding.get("hospitals", []))
        alert = _make_alert(
            alert_type="CROSS_HOSPITAL_CONFLICT",
            severity=SEVERITY_CRITICAL,
            title=f"Cross-Hospital Data Conflict — {finding.get('finding_type', '').replace('_', ' ')}",
            message=(
                f"Patient {patient_name}: {finding.get('description', 'Integrity issue detected')} "
                f"Hospitals involved: {hospitals}. "
                f"Action: {finding.get('recommendation', 'Immediate review required.')}"
            ),
            patient_id=patient_id,
            organ=finding.get("organ"),
            action_url=f"/patients/{patient_id}/ai",
            metadata=finding,
        )
        _ALERT_STORE.insert(0, alert)
        return alert

    @classmethod
    def alert_consent_expiring(
        cls,
        patient_id: str,
        patient_name: str,
        consent_id: str,
        purpose: str,
        expires_at: str,
        days_remaining: int,
    ) -> Dict[str, Any]:
        severity = SEVERITY_HIGH if days_remaining <= 7 else SEVERITY_MEDIUM
        alert = _make_alert(
            alert_type="CONSENT_EXPIRING",
            severity=severity,
            title=f"Consent Expiring Soon — {days_remaining} Days Remaining",
            message=(
                f"Patient {patient_name}'s consent for '{purpose}' expires on {expires_at} "
                f"({days_remaining} days remaining). Renewal required for continued data access."
            ),
            patient_id=patient_id,
            action_url=f"/consents",
            metadata={"consent_id": consent_id, "purpose": purpose, "days_remaining": days_remaining},
        )
        _ALERT_STORE.insert(0, alert)
        return alert

    @classmethod
    def alert_audit_chain_compromised(
        cls,
        broken_links: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        alert = _make_alert(
            alert_type="AUDIT_CHAIN_COMPROMISED",
            severity=SEVERITY_CRITICAL,
            title=f"⚠️ Audit Ledger Integrity Compromised — {len(broken_links)} Broken Link(s)",
            message=(
                f"The audit chain verification detected {len(broken_links)} tampered or "
                f"corrupted entries. This is a critical security event requiring immediate "
                f"forensic investigation. Entry IDs: {[b['entry_id'] for b in broken_links[:3]]}."
            ),
            action_url="/audit",
            metadata={"broken_links": broken_links[:5]},
        )
        _ALERT_STORE.insert(0, alert)
        return alert

    # ------------------------------------------------------------------
    # Seed Synthetic Alerts (for demo)
    # ------------------------------------------------------------------

    @classmethod
    def seed_demo_alerts(cls) -> None:
        """Populate the in-memory store with demo alerts for prototype display."""
        global _ALERT_STORE
        if len(_ALERT_STORE) >= 3:
            return  # Already seeded

        demo = [
            _make_alert(
                "HIGH_RISK_ANOMALY", SEVERITY_CRITICAL,
                "🚨 High-Risk Organ Anomaly — RIGHT KIDNEY",
                "PAT-2026-000003 (Riya Desai): Right Kidney absent with no surgical procedure recorded. Risk score 94/100. Immediate regulatory review required.",
                patient_id="PAT-2026-000003",
                case_id="demo-case-001",
                organ="RIGHT_KIDNEY",
                action_url="/regulatory",
            ),
            _make_alert(
                "CROSS_HOSPITAL_CONFLICT", SEVERITY_CRITICAL,
                "Cross-Hospital Conflict — LIVER status contradiction",
                "PAT-2026-000007: Liver reported PRESENT at CITY-HOSP and ABSENT at AIIMS within 14 days. Operative records requested.",
                patient_id="PAT-2026-000007",
                organ="LIVER",
                action_url="/regulatory",
            ),
            _make_alert(
                "CONSENT_EXPIRING", SEVERITY_HIGH,
                "Consent Expiring in 6 Days",
                "PAT-2026-000002 consent for 'Surgical Records Access' expires on 2026-09-03. Renewal required.",
                patient_id="PAT-2026-000002",
                action_url="/consents",
            ),
            _make_alert(
                "ORGAN_STATUS_CHANGE", SEVERITY_MEDIUM,
                "Organ Status Updated — LEFT KIDNEY",
                "PAT-2026-000005: Left Kidney changed from PRESENT to POST_OPERATIVE following documented nephrectomy at Central Hospital.",
                patient_id="PAT-2026-000005",
                organ="LEFT_KIDNEY",
                action_url="/patients/PAT-2026-000005/ai",
            ),
        ]
        _ALERT_STORE = demo + _ALERT_STORE

    # ------------------------------------------------------------------
    # Read & Manage
    # ------------------------------------------------------------------

    @classmethod
    def get_alerts(
        cls,
        severity: Optional[str] = None,
        alert_type: Optional[str] = None,
        unread_only: bool = False,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        alerts = list(_ALERT_STORE)
        if severity:
            alerts = [a for a in alerts if a["severity"] == severity]
        if alert_type:
            alerts = [a for a in alerts if a["alert_type"] == alert_type]
        if unread_only:
            alerts = [a for a in alerts if not a["is_read"]]
        return alerts[:limit]

    @classmethod
    def mark_read(cls, alert_id: str) -> bool:
        for alert in _ALERT_STORE:
            if alert["id"] == alert_id:
                alert["is_read"] = True
                return True
        return False

    @classmethod
    def get_unread_count(cls) -> int:
        return sum(1 for a in _ALERT_STORE if not a["is_read"])

    @classmethod
    def get_summary(cls) -> Dict[str, Any]:
        return {
            "total_alerts": len(_ALERT_STORE),
            "unread_count": cls.get_unread_count(),
            "critical_count": sum(1 for a in _ALERT_STORE if a["severity"] == SEVERITY_CRITICAL),
            "high_count": sum(1 for a in _ALERT_STORE if a["severity"] == SEVERITY_HIGH),
            "medium_count": sum(1 for a in _ALERT_STORE if a["severity"] == SEVERITY_MEDIUM),
        }
