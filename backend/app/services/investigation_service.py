"""
ORBIT Phase 3 — Investigation Workflow Service
===============================================
Full lifecycle management of Anomaly Cases:
  PENDING_REVIEW → UNDER_INVESTIGATION → ESCALATED | EVIDENCE_REQUESTED
  → RESOLVED_NORMAL | RESOLVED_ANOMALY | CLOSED

All state transitions are logged to the tamper-evident audit ledger.
"""
import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session

from backend.app.models.future import AnomalyCase, EvidenceRecord
from backend.app.models.patient import Patient
from backend.app.models.user import User
from backend.app.audit.ledger import AuditLedger
from backend.app.core.logging import logger


# ---------------------------------------------------------------------------
# Valid status transitions
# ---------------------------------------------------------------------------
VALID_TRANSITIONS: Dict[str, List[str]] = {
    "PENDING_REVIEW":      ["UNDER_INVESTIGATION", "CLOSED", "RESOLVED_NORMAL"],
    "UNDER_INVESTIGATION": ["EVIDENCE_REQUESTED", "ESCALATED", "RESOLVED_NORMAL", "RESOLVED_ANOMALY", "CLOSED"],
    "EVIDENCE_REQUESTED":  ["UNDER_INVESTIGATION", "ESCALATED", "RESOLVED_NORMAL", "RESOLVED_ANOMALY", "CLOSED"],
    "ESCALATED":           ["UNDER_INVESTIGATION", "RESOLVED_NORMAL", "RESOLVED_ANOMALY", "CLOSED"],
    "RESOLVED_NORMAL":     [],   # terminal
    "RESOLVED_ANOMALY":    [],   # terminal
    "CLOSED":              [],   # terminal
    # Legacy aliases from Phase 2 — map to new states
    "REQUEST_EVIDENCE":    [],
    "MARK_EXPLAINED":      [],
}

LEGACY_STATUS_MAP: Dict[str, str] = {
    "REQUEST_EVIDENCE": "EVIDENCE_REQUESTED",
    "MARK_EXPLAINED":   "RESOLVED_NORMAL",
    "ESCALATE":         "ESCALATED",
    "UNDER_REVIEW":     "UNDER_INVESTIGATION",
}


class InvestigationService:
    """
    Manages the full lifecycle of anomaly/investigation cases.
    """

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------

    @classmethod
    def create_case(
        cls,
        db: Session,
        patient_id: uuid.UUID,
        organ: str,
        current_status: str,
        previous_status: str,
        risk_score: int,
        risk_category: str,
        reasons: List[str],
        actor_user: Optional[User] = None,
        evidence_records: Optional[List[Dict[str, Any]]] = None,
    ) -> AnomalyCase:
        """
        Create a new anomaly/investigation case.
        """
        case = AnomalyCase(
            patient_id=patient_id,
            organ=organ,
            current_status=current_status,
            previous_status=previous_status,
            risk_score=risk_score,
            risk_category=risk_category,
            reasons=reasons,
            status="PENDING_REVIEW",
        )
        db.add(case)
        db.flush()  # get case.id

        if evidence_records:
            for ev in evidence_records:
                rec = EvidenceRecord(
                    case_id=case.id,
                    evidence_type=ev.get("evidence_type", "REPORT"),
                    description=ev.get("description", ""),
                    reference_id=ev.get("reference_id"),
                    is_supporting=ev.get("is_supporting", True),
                    source_node=ev.get("source_node"),
                )
                db.add(rec)

        db.commit()
        db.refresh(case)

        # Audit
        AuditLedger.append(
            db=db,
            action="INVESTIGATION_CASE_CREATED",
            entity_type="AnomalyCase",
            entity_id=str(case.id),
            actor_user_id=actor_user.id if actor_user else None,
            patient_id=patient_id,
            hospital_id=actor_user.hospital_id if actor_user else None,
            reason=f"Case opened: {organ} {current_status} (Risk {risk_score}/100)",
        )
        logger.info(f"InvestigationService: Case {case.id} created for patient {patient_id}")
        return case

    # ------------------------------------------------------------------
    # Transition
    # ------------------------------------------------------------------

    @classmethod
    def transition_case(
        cls,
        db: Session,
        case_id: uuid.UUID,
        new_status: str,
        justification: str,
        actor_user: User,
        assignee_id: Optional[uuid.UUID] = None,
    ) -> AnomalyCase:
        """
        Apply a status transition with full audit trail.
        """
        case = db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()
        if not case:
            raise ValueError(f"AnomalyCase {case_id} not found.")

        # Normalise legacy status labels
        canonical_new = LEGACY_STATUS_MAP.get(new_status, new_status)

        allowed = VALID_TRANSITIONS.get(case.status, [])
        if canonical_new not in allowed:
            raise ValueError(
                f"Cannot transition from {case.status!r} to {canonical_new!r}. "
                f"Allowed: {allowed}"
            )

        old_status = case.status
        case.status = canonical_new
        if assignee_id:
            case.assigned_to_user_id = assignee_id

        db.commit()
        db.refresh(case)

        AuditLedger.append(
            db=db,
            action="INVESTIGATION_STATUS_CHANGED",
            entity_type="AnomalyCase",
            entity_id=str(case_id),
            actor_user_id=actor_user.id,
            patient_id=case.patient_id,
            hospital_id=actor_user.hospital_id,
            reason=f"Status: {old_status} → {canonical_new}. Justification: {justification}",
            old_value={"status": old_status},
            new_value={"status": canonical_new},
        )
        logger.info(
            f"InvestigationService: Case {case_id}: {old_status} → {canonical_new} by {actor_user.username}"
        )
        return case

    # ------------------------------------------------------------------
    # Assign
    # ------------------------------------------------------------------

    @classmethod
    def assign_case(
        cls,
        db: Session,
        case_id: uuid.UUID,
        assignee_id: uuid.UUID,
        actor_user: User,
        reason: str = "Case assigned for investigation",
    ) -> AnomalyCase:
        case = db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()
        if not case:
            raise ValueError(f"AnomalyCase {case_id} not found.")

        case.assigned_to_user_id = assignee_id
        db.commit()
        db.refresh(case)

        AuditLedger.append(
            db=db,
            action="INVESTIGATION_CASE_ASSIGNED",
            entity_type="AnomalyCase",
            entity_id=str(case_id),
            actor_user_id=actor_user.id,
            patient_id=case.patient_id,
            hospital_id=actor_user.hospital_id,
            reason=f"Assigned to {assignee_id}. {reason}",
        )
        return case

    # ------------------------------------------------------------------
    # Add Evidence
    # ------------------------------------------------------------------

    @classmethod
    def add_evidence_record(
        cls,
        db: Session,
        case_id: uuid.UUID,
        evidence_type: str,
        description: str,
        actor_user: User,
        reference_id: Optional[str] = None,
        is_supporting: bool = True,
        source_node: Optional[str] = None,
    ) -> EvidenceRecord:
        case = db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()
        if not case:
            raise ValueError(f"AnomalyCase {case_id} not found.")

        rec = EvidenceRecord(
            case_id=case_id,
            evidence_type=evidence_type,
            description=description,
            reference_id=reference_id,
            is_supporting=is_supporting,
            source_node=source_node,
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)

        AuditLedger.append(
            db=db,
            action="EVIDENCE_RECORD_ADDED",
            entity_type="EvidenceRecord",
            entity_id=str(rec.id),
            actor_user_id=actor_user.id,
            patient_id=case.patient_id,
            hospital_id=actor_user.hospital_id,
            reason=f"Evidence [{evidence_type}] added to case {case_id}: {description[:80]}",
        )
        return rec

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    @classmethod
    def get_case(cls, db: Session, case_id: uuid.UUID) -> Optional[AnomalyCase]:
        return db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()

    @classmethod
    def list_cases(
        cls,
        db: Session,
        status: Optional[str] = None,
        risk_category: Optional[str] = None,
        patient_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[AnomalyCase]:
        q = db.query(AnomalyCase)
        if status:
            q = q.filter(AnomalyCase.status == status)
        if risk_category:
            q = q.filter(AnomalyCase.risk_category == risk_category)
        if patient_id:
            q = q.filter(AnomalyCase.patient_id == patient_id)
        return q.order_by(AnomalyCase.created_at.desc()).offset(skip).limit(limit).all()

    @classmethod
    def get_case_timeline(cls, case: AnomalyCase) -> List[Dict[str, Any]]:
        """
        Reconstruct the investigation timeline from related audit logs
        as a lightweight list of events (for the frontend timeline).
        """
        events = []
        for ev in (case.evidence_records or []):
            events.append({
                "event": "EVIDENCE_ADDED",
                "evidence_type": ev.evidence_type,
                "description": ev.description,
                "is_supporting": ev.is_supporting,
                "created_at": ev.created_at.isoformat() if ev.created_at else None,
            })
        return events
