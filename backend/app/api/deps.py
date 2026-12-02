import uuid
from typing import Generator, Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.core.security import decode_token
from backend.app.core.exceptions import UnauthorizedException, ForbiddenException
from backend.app.security.permissions import Permission, has_permission

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Dependency extracting and validating authenticated user from JWT bearer token."""
    if not token:
        raise UnauthorizedException("Authentication token required")
    
    try:
        payload = decode_token(token, is_refresh=False)
        user_id_str = payload.get("user_id")
        if not user_id_str:
            raise UnauthorizedException("Malformed token payload")
        user_id = uuid.UUID(user_id_str)
    except Exception:
        raise UnauthorizedException("Could not validate credentials or token expired")

    user = db.query(User).filter(User.id == user_id, User.is_deleted == False).first()
    if not user:
        raise UnauthorizedException("User no longer exists")
    if not user.is_active:
        raise UnauthorizedException("User account is inactive")
        
    return user

def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    return current_user
