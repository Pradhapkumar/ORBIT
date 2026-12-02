import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.audit import AuditLogOut
from backend.app.audit.service import AuditService
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission

router = APIRouter(prefix="/audit", tags=["Audit Log"])

@router.get("", response_model=List[AuditLogOut])
def get_audit_trail(
    patient_id: Optional[uuid.UUID] = Query(None),
    actor_user_id: Optional[uuid.UUID] = Query(None),
    action: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.READ_AUDIT)(current_user)

    logs = AuditService.get_logs(
        db=db,
        patient_id=patient_id,
        actor_user_id=actor_user_id,
        action=action,
        skip=skip,
        limit=limit
    )

    results = []
    for item in logs:
        out = AuditLogOut.model_validate(item)
        out.actor_username = item.actor_user.username if item.actor_user else None
        out.actor_role = item.actor_user.role_name if item.actor_user else None
        out.hospital_name = item.hospital.name if item.hospital else None
        out.patient_identifier = item.patient.patient_id if item.patient else None
        results.append(out)

    return results
