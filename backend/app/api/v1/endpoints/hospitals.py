import uuid
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.hospital import HospitalOut, HospitalCreate
from backend.app.services.hospital_service import HospitalService
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission

router = APIRouter(prefix="/hospitals", tags=["Hospitals"])

@router.get("", response_model=List[HospitalOut])
def get_hospitals(
    db: Session = Depends(get_db)
):
    return HospitalService.get_hospitals(db)

@router.get("/{hospital_id}", response_model=HospitalOut)
def get_hospital_by_id(
    hospital_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    return HospitalService.get_hospital_by_id(db, hospital_id)

@router.post("", response_model=HospitalOut, status_code=status.HTTP_201_CREATED)
def create_hospital(
    hospital_in: HospitalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_permission(Permission.MANAGE_HOSPITAL)(current_user)
    return HospitalService.create_hospital(db, hospital_in)
