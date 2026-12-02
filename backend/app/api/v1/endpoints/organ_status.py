from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.organ import OrganStatusCreate, OrganStatusOut
from backend.app.services.organ_service import OrganService
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission

router = APIRouter(prefix="/organ-status", tags=["Organ Status"])

@router.post("", response_model=OrganStatusOut, status_code=status.HTTP_201_CREATED)
def record_organ_status(
    organ_in: OrganStatusCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.WRITE_ORGAN_STATUS)(current_user)

    status_rec = OrganService.create_organ_status(
        db=db,
        organ_in=organ_in,
        actor_user=current_user
    )

    out = OrganStatusOut.model_validate(status_rec)
    out.hospital_name = status_rec.hospital.name if status_rec.hospital else None
    out.hospital_code = status_rec.hospital.code if status_rec.hospital else None
    out.recorded_by_name = current_user.full_name
    return out
