import uuid
from typing import Optional, Any, Dict
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class AuditLogOut(BaseModel):
    id: uuid.UUID
    actor_user_id: Optional[uuid.UUID] = None
    actor_username: Optional[str] = None
    actor_role: Optional[str] = None
    hospital_id: Optional[uuid.UUID] = None
    hospital_name: Optional[str] = None
    patient_id: Optional[uuid.UUID] = None
    patient_identifier: Optional[str] = None
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    old_value: Optional[Dict[str, Any]] = None
    new_value: Optional[Dict[str, Any]] = None
    reason: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
