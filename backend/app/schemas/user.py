import uuid
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr

class RoleOut(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    role_name: str
    phone: Optional[str] = None
    hospital_id: Optional[uuid.UUID] = None

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: uuid.UUID
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
