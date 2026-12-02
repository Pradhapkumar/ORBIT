import uuid
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class ConsentCreate(BaseModel):
    patient_id: uuid.UUID
    requesting_hospital_id: uuid.UUID
    requested_scope: str = "FULL_AUTHORIZED_HISTORY" # PROFILE, MEDICAL_HISTORY, ORGAN_HISTORY, REPORTS, FULL_AUTHORIZED_HISTORY
    purpose: str = "Clinical Care & Treatment Continuity"
    expires_in_days: int = 30

class ConsentRevokeRequest(BaseModel):
    reason: str = "Patient requested revocation"

class ConsentOut(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_identifier: Optional[str] = None
    patient_name: Optional[str] = None
    requesting_hospital_id: uuid.UUID
    requesting_hospital_name: Optional[str] = None
    requesting_hospital_code: Optional[str] = None
    requested_scope: str
    purpose: str
    status: str # PENDING, GRANTED, DENIED, REVOKED, EXPIRED
    granted_at: datetime
    expires_at: datetime
    revoked_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
