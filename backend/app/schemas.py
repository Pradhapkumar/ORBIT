from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional, Any
from datetime import datetime

# --- AUTH & USER ---
class UserBase(BaseModel):
    username: str
    role: str
    email: Optional[str] = None
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str
    patient_id: Optional[str] = None

# --- HOSPITAL ---
class HospitalResponse(BaseModel):
    id: int
    code: str
    name: str
    location: Optional[str] = None
    contact_info: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# --- DEMOGRAPHICS ---
class PatientBase(BaseModel):
    unique_patient_id: str
    first_name: str
    last_name: str
    date_of_birth: str
    gender: str
    blood_group: str
    current_status: str

class PatientResponse(PatientBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# --- CLINICAL ELEMENTS ---
class DiagnosisResponse(BaseModel):
    id: int
    code: str
    description: str
    status: str
    diagnosed_date: datetime
    model_config = ConfigDict(from_attributes=True)

class MedicationResponse(BaseModel):
    id: int
    name: str
    dosage: str
    frequency: str
    status: str
    start_date: datetime
    end_date: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class AllergyResponse(BaseModel):
    id: int
    allergen: str
    severity: str
    status: str
    model_config = ConfigDict(from_attributes=True)

class ObservationResponse(BaseModel):
    id: int
    category: str
    code: str
    description: str
    value_text: Optional[str] = None
    value_numeric: Optional[float] = None
    unit: Optional[str] = None
    observed_date: datetime
    model_config = ConfigDict(from_attributes=True)

class DiagnosticReportResponse(BaseModel):
    id: int
    title: str
    category: str
    findings: str
    conclusion: Optional[str] = None
    report_date: datetime
    model_config = ConfigDict(from_attributes=True)

class ProcedureResponse(BaseModel):
    id: int
    code: str
    description: str
    status: str
    procedure_date: datetime
    model_config = ConfigDict(from_attributes=True)

class OrganStatusResponse(BaseModel):
    id: int
    organ_name: str
    status: str
    verified_by_procedure_id: Optional[int] = None
    source_report_id: Optional[int] = None
    recorded_date: datetime
    model_config = ConfigDict(from_attributes=True)

# --- TIMELINE ---
class TimelineEventResponse(BaseModel):
    id: str  # Unique event representation
    type: str  # ENCOUNTER, DIAGNOSIS, MEDICATION, OBSERVATION, REPORT, PROCEDURE, ORGAN_STATUS
    date: str
    title: str
    description: str
    hospital_name: str
    hospital_code: str
    reference_id: Optional[str] = None
    details: Optional[dict] = None

# --- CONSENT ---
class ConsentCreate(BaseModel):
    patient_id: str
    granted_to_user_id: Optional[int] = None
    granted_to_hospital_id: Optional[int] = None
    access_scope: str  # READ_ALL, READ_TIMELINE, READ_ORGAN_STATUS
    status: str = "ACTIVE"
    expiration_days: int = 30

class ConsentResponse(BaseModel):
    id: int
    patient_id: int
    unique_patient_id: str
    granted_to_username: Optional[str] = None
    granted_to_hospital_name: Optional[str] = None
    access_scope: str
    status: str
    expiration_date: datetime
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- AUDIT ---
class AuditLogResponse(BaseModel):
    id: int
    username: str
    role: str
    patient_id: Optional[str] = None
    action: str
    resource_type: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    timestamp: datetime
    hospital_name: Optional[str] = None
    reason: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# --- EVIDENCE & ANOMALIES ---
class EvidenceRecordResponse(BaseModel):
    id: int
    type: str
    description: str
    reference_id: Optional[str] = None
    is_supporting: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class AnomalyCaseResponse(BaseModel):
    id: int
    patient_id: int
    unique_patient_id: str
    patient_name: str
    organ_name: str
    current_status: str
    previous_status: str
    risk_score: int
    risk_category: str
    reasons: List[str]
    status: str
    created_date: datetime
    assigned_username: Optional[str] = None
    evidence_records: List[EvidenceRecordResponse] = []
    model_config = ConfigDict(from_attributes=True)

# --- AI ANALYSIS ---
class AiAnalysisResponse(BaseModel):
    risk_level: str  # NORMAL, REVIEW, HIGH
    risk_score: int
    organ: str
    previous_status: str
    current_status: str
    reasons: List[str]
    recommendation: str
    evidence: List[dict]
    disclaimer: str

# --- MEDICAL EVENTS (CREATE) ---
class MedicalEventCreate(BaseModel):
    patient_id: str
    hospital_code: str
    encounter_type: str # INPATIENT, OUTPATIENT, EMERGENCY
    reason: str
    # Diagnosis optional
    diagnosis_code: Optional[str] = None
    diagnosis_desc: Optional[str] = None
    # Procedure optional
    procedure_code: Optional[str] = None
    procedure_desc: Optional[str] = None
    # Diagnostic Report optional
    report_title: Optional[str] = None
    report_category: Optional[str] = None # CT, ULTRASOUND, MRI, XRAY
    report_findings: Optional[str] = None
    report_conclusion: Optional[str] = None
    # Organ Status updating
    organ_name: Optional[str] = None
    organ_status: Optional[str] = None
