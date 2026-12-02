import uuid
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr

class EmergencyContact(BaseModel):
    name: str
    relation: str
    phone: str

class PatientBase(BaseModel):
    patient_id: str
    first_name: str
    last_name: str
    date_of_birth: str
    gender: str
    blood_group: str = "UNKNOWN"
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    emergency_contact: Optional[Dict[str, Any]] = None
    allergies: List[str] = []
    key_conditions: List[str] = []
    risk_status: str = "NORMAL"
    current_hospital_id: Optional[uuid.UUID] = None

class PatientCreate(PatientBase):
    pass

class PatientOut(PatientBase):
    id: uuid.UUID
    full_name: str
    current_hospital_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PatientDetailOut(PatientOut):
    total_encounters: int = 0
    total_procedures: int = 0
    total_reports: int = 0
    active_consents_count: int = 0
    last_visit_date: Optional[str] = None
