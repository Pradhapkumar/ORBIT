import uuid
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, EmailStr

class UserLogin(BaseModel):
    username_or_email: str
    password: str

class RefreshRequest(BaseModel):
    refresh_token: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: uuid.UUID
    username: str
    role: str
    patient_id: Optional[str] = None
    hospital_id: Optional[uuid.UUID] = None

class UserMeResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    username: str
    full_name: str
    role_name: str
    phone: Optional[str] = None
    hospital_id: Optional[uuid.UUID] = None
    patient_id: Optional[str] = None
    permissions: List[str] = []

    model_config = ConfigDict(from_attributes=True)
