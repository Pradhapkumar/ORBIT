from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.clinical import MedicalEventCreate, MedicalEventOut
from backend.app.services.timeline_service import TimelineService
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission

router = APIRouter(prefix="/medical-events", tags=["Medical Events"])

@router.post("", response_model=MedicalEventOut, status_code=status.HTTP_201_CREATED)
def create_medical_event(
    event_in: MedicalEventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.WRITE_CLINICAL)(current_user)
    
    event = TimelineService.create_medical_event(
        db=db,
        event_in=event_in,
        actor_user=current_user
    )
    
    out = MedicalEventOut.model_validate(event)
    out.hospital_name = event.hospital.name if event.hospital else None
    return out
