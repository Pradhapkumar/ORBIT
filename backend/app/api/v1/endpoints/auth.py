from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.schemas.auth import UserLogin, RefreshRequest, TokenResponse, UserMeResponse
from backend.app.services.auth_service import AuthService
from backend.app.api.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.security.permissions import ROLE_PERMISSIONS

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse)
def login(
    login_data: UserLogin,
    request: Request,
    db: Session = Depends(get_db)
):
    ip_addr = request.client.host if request.client else None
    user_agent = request.headers.get("User-Agent")
    return AuthService.login(
        db=db,
        username_or_email=login_data.username_or_email,
        password=login_data.password,
        ip_address=ip_addr,
        user_agent=user_agent
    )

@router.post("/refresh", response_model=dict)
def refresh_token(
    refresh_data: RefreshRequest,
    db: Session = Depends(get_db)
):
    return AuthService.refresh_access_token(
        db=db,
        refresh_token=refresh_data.refresh_token
    )

@router.get("/me", response_model=UserMeResponse)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    patient_id_str = None
    if current_user.role_name == "PATIENT":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if patient:
            patient_id_str = patient.patient_id

    permissions = [p.value for p in ROLE_PERMISSIONS.get(current_user.role_name, set())]
    
    return UserMeResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        role_name=current_user.role_name,
        phone=current_user.phone,
        hospital_id=current_user.hospital_id,
        patient_id=patient_id_str,
        permissions=permissions
    )
