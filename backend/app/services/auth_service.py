import uuid
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.core.security import verify_password, create_access_token, create_refresh_token, decode_token
from backend.app.core.exceptions import UnauthorizedException, NotFoundException
from backend.app.audit.service import AuditService

class AuthService:
    @staticmethod
    def authenticate_user(db: Session, username_or_email: str, password: str) -> User:
        user = db.query(User).filter(
            (User.email == username_or_email.lower()) | (User.username == username_or_email)
        ).first()
        
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid username or password")
        
        if not user.is_active:
            raise UnauthorizedException("User account is deactivated")
            
        return user

    @staticmethod
    def login(db: Session, username_or_email: str, password: str, ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> Dict[str, Any]:
        user = AuthService.authenticate_user(db, username_or_email, password)
        
        # Check if user is mapped to a patient
        patient_id_str = None
        if user.role_name == "PATIENT":
            patient = db.query(Patient).filter(Patient.user_id == user.id).first()
            if patient:
                patient_id_str = patient.patient_id

        access_token = create_access_token(
            subject=user.username,
            user_id=user.id,
            role=user.role_name,
            hospital_id=user.hospital_id
        )
        refresh_token = create_refresh_token(
            subject=user.username,
            user_id=user.id
        )

        AuditService.log(
            db=db,
            action="USER_LOGIN",
            entity_type="User",
            entity_id=str(user.id),
            actor_user=user,
            reason="User logged in via password authentication",
            ip_address=ip_address,
            user_agent=user_agent
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user_id": user.id,
            "username": user.username,
            "role": user.role_name,
            "patient_id": patient_id_str,
            "hospital_id": user.hospital_id
        }

    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> Dict[str, Any]:
        try:
            payload = decode_token(refresh_token, is_refresh=True)
            user_id = uuid.UUID(payload.get("user_id"))
        except Exception:
            raise UnauthorizedException("Invalid or expired refresh token")

        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            raise UnauthorizedException("User account is no longer valid")

        access_token = create_access_token(
            subject=user.username,
            user_id=user.id,
            role=user.role_name,
            hospital_id=user.hospital_id
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
