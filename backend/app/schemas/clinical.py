import uuid
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class EncounterCreate(BaseModel):
    patient_id: uuid.UUID
    hospital_id: uuid.UUID
    encounter_type: str = "OUTPATIENT"
    start_date: datetime
    end_date: Optional[datetime] = None
    reason: Optional[str] = None
    status: str = "COMPLETED"

class EncounterOut(EncounterCreate):
    id: uuid.UUID
    doctor_id: Optional[uuid.UUID] = None
    hospital_name: Optional[str] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class DiagnosisOut(BaseModel):
    id: uuid.UUID
    code: str
    description: str
    status: str
    diagnosed_date: datetime
    model_config = ConfigDict(from_attributes=True)

class MedicationOut(BaseModel):
    id: uuid.UUID
    name: str
    dosage: str
    frequency: str
    route: str
    status: str
    start_date: datetime
    end_date: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class ObservationOut(BaseModel):
    id: uuid.UUID
    category: str
    code: str
    description: str
    value_text: Optional[str] = None
    value_numeric: Optional[float] = None
    unit: Optional[str] = None
    observed_date: datetime
    model_config = ConfigDict(from_attributes=True)

class DiagnosticReportOut(BaseModel):
    id: uuid.UUID
    title: str
    category: str
    findings: str
    conclusion: Optional[str] = None
    report_date: datetime
    model_config = ConfigDict(from_attributes=True)

class ProcedureOut(BaseModel):
    id: uuid.UUID
    code: str
    description: str
    category: str
    status: str
    procedure_date: datetime
    notes: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class MedicalEventCreate(BaseModel):
    patient_id: uuid.UUID
    hospital_id: uuid.UUID
    event_type: str # VISIT, DIAGNOSIS, MEDICATION, LAB, IMAGING, PROCEDURE, ORGAN_STATUS, OTHER
    event_date: datetime
    title: str
    description: str
    source: str = "HOSPITAL_EMR"
    source_record_id: Optional[str] = None
    metadata_json: Optional[Dict[str, Any]] = None

class MedicalEventOut(MedicalEventCreate):
    id: uuid.UUID
    created_by_user_id: Optional[uuid.UUID] = None
    hospital_name: Optional[str] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TimelineEventOut(BaseModel):
    """Unified chronological presentation model for cross-hospital clinical timeline."""
    id: str
    type: str # VISIT, DIAGNOSIS, MEDICATION, LAB, IMAGING, PROCEDURE, ORGAN_STATUS, OTHER
    date: str
    title: str
    description: str
    hospital_name: str
    hospital_code: str
    reference_id: Optional[str] = None
    source_record_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
