from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.clinical import EncounterCreate, EncounterOut
from backend.app.models.clinical import Encounter
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission
from backend.app.audit.service import AuditService

router = APIRouter(prefix="/encounters", tags=["Encounters"])

@router.post("", response_model=EncounterOut, status_code=status.HTTP_201_CREATED)
def create_encounter(
    encounter_in: EncounterCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only DOCTOR, HOSPITAL_ADMIN, or SYSTEM_ADMIN can create encounters
    require_permission(Permission.WRITE_CLINICAL)(current_user)

    encounter = Encounter(
        patient_id=encounter_in.patient_id,
        hospital_id=encounter_in.hospital_id,
        doctor_id=current_user.id,
        encounter_type=encounter_in.encounter_type,
        start_date=encounter_in.start_date,
        end_date=encounter_in.end_date,
        reason=encounter_in.reason,
        status=encounter_in.status
    )
    db.add(encounter)
    db.commit()
    db.refresh(encounter)

    AuditService.log(
        db=db,
        action="MEDICAL_RECORD_CREATED",
        entity_type="Encounter",
        entity_id=str(encounter.id),
        actor_user=current_user,
        patient_id=encounter.patient_id,
        hospital_id=encounter.hospital_id,
        reason=f"Created {encounter.encounter_type} encounter"
    )

    out = EncounterOut.model_validate(encounter)
    out.hospital_name = encounter.hospital.name if encounter.hospital else None
    return out
