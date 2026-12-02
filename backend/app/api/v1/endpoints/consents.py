import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.consent import ConsentCreate, ConsentRevokeRequest, ConsentOut
from backend.app.services.consent_service import ConsentService
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission

router = APIRouter(prefix="/consents", tags=["Consents"])

@router.post("", response_model=ConsentOut, status_code=status.HTTP_201_CREATED)
def create_consent(
    consent_in: ConsentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.WRITE_CONSENT)(current_user)
    
    consent = ConsentService.create_consent(db, consent_in, current_user)
    
    out = ConsentOut.model_validate(consent)
    out.patient_identifier = consent.patient.patient_id if consent.patient else None
    out.patient_name = consent.patient.full_name if consent.patient else None
    out.requesting_hospital_name = consent.requesting_hospital.name if consent.requesting_hospital else None
    out.requesting_hospital_code = consent.requesting_hospital.code if consent.requesting_hospital else None
    return out

@router.get("", response_model=List[ConsentOut])
def list_consents(
    patient_id: Optional[uuid.UUID] = None,
    hospital_id: Optional[uuid.UUID] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.READ_CONSENT)(current_user)
    
    # If patient, restrict to own consents
    if current_user.role_name == "PATIENT":
        pat = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if pat:
            patient_id = pat.id
        else:
            return []

    consents = ConsentService.list_consents(db, patient_id=patient_id, hospital_id=hospital_id)
    
    results = []
    for c in consents:
        out = ConsentOut.model_validate(c)
        out.patient_identifier = c.patient.patient_id if c.patient else None
        out.patient_name = c.patient.full_name if c.patient else None
        out.requesting_hospital_name = c.requesting_hospital.name if c.requesting_hospital else None
        out.requesting_hospital_code = c.requesting_hospital.code if c.requesting_hospital else None
        results.append(out)
        
    return results

@router.post("/{consent_id}/revoke", response_model=ConsentOut)
def revoke_consent(
    consent_id: uuid.UUID,
    revoke_in: ConsentRevokeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.WRITE_CONSENT)(current_user)
    
    consent = ConsentService.revoke_consent(db, consent_id, revoke_in.reason, current_user)
    
    out = ConsentOut.model_validate(consent)
    out.patient_identifier = consent.patient.patient_id if consent.patient else None
    out.patient_name = consent.patient.full_name if consent.patient else None
    out.requesting_hospital_name = consent.requesting_hospital.name if consent.requesting_hospital else None
    out.requesting_hospital_code = consent.requesting_hospital.code if consent.requesting_hospital else None
    return out
