from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.patient import PatientOut, PatientDetailOut
from backend.app.schemas.clinical import TimelineEventOut
from backend.app.schemas.organ import OrganCardOut
from backend.app.services.patient_service import PatientService
from backend.app.services.timeline_service import TimelineService
from backend.app.services.organ_service import OrganService
from backend.app.api.deps import get_current_user
from backend.app.models.user import User
from backend.app.audit.service import AuditService
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("", response_model=List[PatientOut])
def list_or_search_patients(
    q: Optional[str] = Query(None, description="Search query by Patient ID, Name, Phone or Email"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    request: Request = None
):
    # Patient role can only see themselves
    if current_user.role_name == "PATIENT":
        from backend.app.models.patient import Patient
        patient = db.query(Patient).filter(Patient.user_id == current_user.id, Patient.is_deleted == False).first()
        if not patient:
            return []
        return [patient]

    patients = PatientService.search_patients(db, query=q, limit=limit, skip=skip)
    
    # Audit log the search query
    ip_addr = request.client.host if request and request.client else None
    AuditService.log(
        db=db,
        action="SEARCH_PATIENTS",
        entity_type="PatientList",
        actor_user=current_user,
        reason=f"Patient registry search with filter '{q or 'ALL'}'",
        ip_address=ip_addr
    )
    return patients

@router.get("/{patient_id}", response_model=PatientDetailOut)
def get_patient_profile(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    request: Request = None
):
    patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
    PatientService.check_patient_access(current_user, patient, db, action="VIEW_PROFILE")

    # Log patient record access
    ip_addr = request.client.host if request and request.client else None
    AuditService.log(
        db=db,
        action="PATIENT_VIEWED",
        entity_type="Patient",
        entity_id=str(patient.id),
        actor_user=current_user,
        patient_id=patient.id,
        reason="Viewed patient demographics and clinical profile card",
        ip_address=ip_addr
    )

    stats = PatientService.get_patient_detail_stats(db, patient)
    
    # Merge model and stats
    res = PatientDetailOut.model_validate(patient)
    res.total_encounters = stats["total_encounters"]
    res.total_procedures = stats["total_procedures"]
    res.total_reports = stats["total_reports"]
    res.active_consents_count = stats["active_consents_count"]
    res.last_visit_date = stats["last_visit_date"]
    res.current_hospital_name = patient.current_hospital.name if patient.current_hospital else None
    return res

@router.get("/{patient_id}/timeline", response_model=List[TimelineEventOut])
def get_patient_medical_timeline(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    request: Request = None
):
    patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
    PatientService.check_patient_access(current_user, patient, db, action="VIEW_TIMELINE")

    timeline = TimelineService.get_longitudinal_timeline(db, patient)

    ip_addr = request.client.host if request and request.client else None
    AuditService.log(
        db=db,
        action="RECORD_ACCESSED",
        entity_type="MedicalTimeline",
        entity_id=str(patient.id),
        actor_user=current_user,
        patient_id=patient.id,
        reason="Requested cross-hospital longitudinal medical timeline",
        ip_address=ip_addr
    )
    return timeline

@router.get("/{patient_id}/organ-status", response_model=List[OrganCardOut])
def get_patient_organ_status_cards(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    request: Request = None
):
    patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
    PatientService.check_patient_access(current_user, patient, db, action="VIEW_ORGAN_STATUS")

    cards = OrganService.get_patient_organ_cards(db, patient)

    ip_addr = request.client.host if request and request.client else None
    AuditService.log(
        db=db,
        action="RECORD_ACCESSED",
        entity_type="OrganStatusLedger",
        entity_id=str(patient.id),
        actor_user=current_user,
        patient_id=patient.id,
        reason="Viewed organ traceability status matrix and historical records",
        ip_address=ip_addr
    )
    return cards
