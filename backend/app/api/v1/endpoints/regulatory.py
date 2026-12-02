import uuid
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.regulatory import RegulatoryDashboardOut, AnomalyCaseOut, EvidenceRecordOut
from backend.app.models.future import AnomalyCase, EvidenceRecord
from backend.app.models.patient import Patient
from backend.app.models.hospital import Hospital
from backend.app.models.clinical import MedicalEvent
from backend.app.models.organ import OrganStatus
from backend.app.models.audit import AuditLog
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission
from backend.app.core.exceptions import NotFoundException

router = APIRouter(prefix="/regulatory", tags=["Regulatory & Compliance"])

@router.get("/dashboard", response_model=RegulatoryDashboardOut)
def get_regulatory_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.READ_REGULATORY)(current_user)

    total_patients = db.query(Patient).filter(Patient.is_deleted == False).count()
    total_hospitals = db.query(Hospital).filter(Hospital.is_active == True).count()
    total_med_events = db.query(MedicalEvent).count()
    total_organ_events = db.query(OrganStatus).count()
    total_audits = db.query(AuditLog).count()

    pending_reviews = db.query(AnomalyCase).filter(AnomalyCase.status == "PENDING_REVIEW").count()
    high_risk_count = db.query(AnomalyCase).filter(AnomalyCase.risk_category == "HIGH_RISK").count()

    cases = db.query(AnomalyCase).order_by(AnomalyCase.created_at.desc()).limit(20).all()
    
    recent_anomalies: List[AnomalyCaseOut] = []
    for c in cases:
        ev_records = [
            EvidenceRecordOut.model_validate(ev) for ev in c.evidence_records
        ]
        out = AnomalyCaseOut(
            id=c.id,
            patient_id=c.patient_id,
            patient_identifier=c.patient.patient_id if c.patient else None,
            patient_name=c.patient.full_name if c.patient else None,
            organ=c.organ,
            current_status=c.current_status,
            previous_status=c.previous_status,
            risk_score=c.risk_score,
            risk_category=c.risk_category,
            reasons=c.reasons,
            status=c.status,
            assigned_to_username=c.assigned_to.username if c.assigned_to else None,
            created_at=c.created_at,
            evidence_records=ev_records
        )
        recent_anomalies.append(out)

    return RegulatoryDashboardOut(
        total_patients=total_patients,
        total_hospitals=total_hospitals,
        total_medical_events=total_med_events,
        total_organ_events=total_organ_events,
        total_audit_events=total_audits,
        pending_reviews_count=pending_reviews,
        high_risk_anomalies_count=high_risk_count,
        recent_anomalies=recent_anomalies
    )

@router.get("/anomalies/{case_id}", response_model=AnomalyCaseOut)
def get_anomaly_case(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.READ_REGULATORY)(current_user)

    case = db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()
    if not case:
        raise NotFoundException("AnomalyCase", case_id)

    ev_records = [
        EvidenceRecordOut.model_validate(ev) for ev in case.evidence_records
    ]
    return AnomalyCaseOut(
        id=case.id,
        patient_id=case.patient_id,
        patient_identifier=case.patient.patient_id if case.patient else None,
        patient_name=case.patient.full_name if case.patient else None,
        organ=case.organ,
        current_status=case.current_status,
        previous_status=case.previous_status,
        risk_score=case.risk_score,
        risk_category=case.risk_category,
        reasons=case.reasons,
        status=case.status,
        assigned_to_username=case.assigned_to.username if case.assigned_to else None,
        created_at=case.created_at,
        evidence_records=ev_records
    )
