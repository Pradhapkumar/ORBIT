import uuid
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class EvidenceRecordOut(BaseModel):
    id: uuid.UUID
    evidence_type: str
    description: str
    reference_id: Optional[str] = None
    is_supporting: bool
    source_node: Optional[str] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class AnomalyCaseOut(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_identifier: Optional[str] = None
    patient_name: Optional[str] = None
    organ: str
    current_status: str
    previous_status: str
    risk_score: int
    risk_category: str
    reasons: List[str]
    status: str
    assigned_to_username: Optional[str] = None
    created_at: datetime
    evidence_records: List[EvidenceRecordOut] = []

    model_config = ConfigDict(from_attributes=True)

class RegulatoryDashboardOut(BaseModel):
    total_patients: int
    total_hospitals: int
    total_medical_events: int
    total_organ_events: int
    total_audit_events: int
    pending_reviews_count: int
    high_risk_anomalies_count: int
    recent_anomalies: List[AnomalyCaseOut] = []
