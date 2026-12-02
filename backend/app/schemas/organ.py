import uuid
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class OrganStatusCreate(BaseModel):
    patient_id: uuid.UUID
    hospital_id: uuid.UUID
    organ: str # RIGHT_KIDNEY, LEFT_KIDNEY, LIVER, HEART, RIGHT_LUNG, LEFT_LUNG, PANCREAS
    status: str # PRESENT, ABSENT, ABNORMAL, TRANSPLANTED, POST_OPERATIVE, UNKNOWN, NEEDS_REVIEW
    event_date: datetime
    confidence: Optional[float] = 1.0
    notes: Optional[str] = None
    evidence_record_id: Optional[uuid.UUID] = None
    source_report_id: Optional[uuid.UUID] = None
    verified_procedure_id: Optional[uuid.UUID] = None

class OrganStatusOut(OrganStatusCreate):
    id: uuid.UUID
    hospital_name: Optional[str] = None
    hospital_code: Optional[str] = None
    recorded_by_name: Optional[str] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class OrganHistoryItem(BaseModel):
    id: uuid.UUID
    status: str
    event_date: str
    hospital_name: str
    hospital_code: str
    source_description: str
    confidence: Optional[float] = None
    notes: Optional[str] = None

class OrganCardOut(BaseModel):
    organ: str
    current_status: str # PRESENT, ABSENT, ABNORMAL, TRANSPLANTED, POST_OPERATIVE, UNKNOWN, NEEDS_REVIEW
    last_verified_date: Optional[str] = None
    last_hospital_name: Optional[str] = None
    last_hospital_code: Optional[str] = None
    history: List[OrganHistoryItem] = []
