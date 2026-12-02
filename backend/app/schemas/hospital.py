import uuid
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class HospitalBase(BaseModel):
    code: str
    name: str
    location: str
    address: Optional[str] = None
    contact_email: Optional[str] = None
    phone: Optional[str] = None
    facility_type: str = "GENERAL_HOSPITAL"

class HospitalCreate(HospitalBase):
    pass

class HospitalOut(HospitalBase):
    id: uuid.UUID
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
