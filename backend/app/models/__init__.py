from backend.app.models.base import Base, CommonMixin
from backend.app.models.user import User, Role, UserRole
from backend.app.models.hospital import Hospital, HospitalUser
from backend.app.models.patient import Patient, PatientIdentifier
from backend.app.models.clinical import (
    Encounter,
    Diagnosis,
    Medication,
    Allergy,
    Observation,
    DiagnosticReport,
    Procedure,
    MedicalEvent
)
from backend.app.models.organ import OrganStatus
from backend.app.models.consent import Consent, ConsentEvent
from backend.app.models.audit import AuditLog
from backend.app.models.future import (
    EvidenceRecord,
    AnomalyCase,
    AIAnalysisResult,
    MultimodalEvidenceItem,
    HealthTrend,
    CareGap,
    PredictionResult,
    ModelRegistry,
    DatasetVersion
)

__all__ = [
    "Base",
    "CommonMixin",
    "User",
    "Role",
    "UserRole",
    "Hospital",
    "HospitalUser",
    "Patient",
    "PatientIdentifier",
    "Encounter",
    "Diagnosis",
    "Medication",
    "Allergy",
    "Observation",
    "DiagnosticReport",
    "Procedure",
    "MedicalEvent",
    "OrganStatus",
    "Consent",
    "ConsentEvent",
    "AuditLog",
    "EvidenceRecord",
    "AnomalyCase",
    "AIAnalysisResult",
    "MultimodalEvidenceItem",
    "HealthTrend",
    "CareGap",
    "PredictionResult",
    "ModelRegistry",
    "DatasetVersion"
]
