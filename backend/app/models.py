import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.orm import relationship
from backend.app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # PATIENT, DOCTOR, HOSPITAL_ADMIN, REGULATOR
    email = Column(String(100), unique=True, index=True, nullable=True)
    full_name = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    patient_profile = relationship("Patient", back_populates="user", uselist=False)

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    unique_patient_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. PAT-1001
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(String(50), nullable=False)
    gender = Column(String(20), nullable=False)
    blood_group = Column(String(10), nullable=False)
    current_status = Column(String(50), default="NORMAL") # NORMAL, REVIEW, HIGH_RISK
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="patient_profile")
    encounters = relationship("Encounter", back_populates="patient", cascade="all, delete-orphan")
    diagnoses = relationship("Diagnosis", back_populates="patient", cascade="all, delete-orphan")
    medications = relationship("Medication", back_populates="patient", cascade="all, delete-orphan")
    allergies = relationship("Allergy", back_populates="patient", cascade="all, delete-orphan")
    observations = relationship("Observation", back_populates="patient", cascade="all, delete-orphan")
    diagnostic_reports = relationship("DiagnosticReport", back_populates="patient", cascade="all, delete-orphan")
    procedures = relationship("Procedure", back_populates="patient", cascade="all, delete-orphan")
    organ_statuses = relationship("OrganStatus", back_populates="patient", cascade="all, delete-orphan")
    consents = relationship("Consent", back_populates="patient", cascade="all, delete-orphan")
    anomaly_cases = relationship("AnomalyCase", back_populates="patient", cascade="all, delete-orphan")

class Hospital(Base):
    __tablename__ = "hospitals"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)  # HOSP-A
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    contact_info = Column(String(255), nullable=True)

class Encounter(Base):
    __tablename__ = "encounters"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    type = Column(String(50), nullable=False)  # INPATIENT, OUTPATIENT, EMERGENCY
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=True)
    reason = Column(String(255), nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="encounters")
    hospital = relationship("Hospital")
    doctor = relationship("User")
    diagnoses = relationship("Diagnosis", back_populates="encounter")
    medications = relationship("Medication", back_populates="encounter")
    observations = relationship("Observation", back_populates="encounter")
    diagnostic_reports = relationship("DiagnosticReport", back_populates="encounter")
    procedures = relationship("Procedure", back_populates="encounter")

class Diagnosis(Base):
    __tablename__ = "diagnoses"
    id = Column(Integer, primary_key=True, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    code = Column(String(50), nullable=False)  # ICD-10 code
    description = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)  # ACTIVE, RESOLVED
    diagnosed_date = Column(DateTime, nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="diagnoses")
    patient = relationship("Patient", back_populates="diagnoses")

class Medication(Base):
    __tablename__ = "medications"
    id = Column(Integer, primary_key=True, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    name = Column(String(255), nullable=False)
    dosage = Column(String(100), nullable=False)
    frequency = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)  # ACTIVE, COMPLETED
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=True)

    # Relationships
    encounter = relationship("Encounter", back_populates="medications")
    patient = relationship("Patient", back_populates="medications")

class Allergy(Base):
    __tablename__ = "allergies"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    allergen = Column(String(255), nullable=False)
    severity = Column(String(50), nullable=False)  # MILD, MODERATE, SEVERE
    status = Column(String(50), nullable=False)  # ACTIVE, INACTIVE

    # Relationships
    patient = relationship("Patient", back_populates="allergies")

class Observation(Base):
    __tablename__ = "observations"
    id = Column(Integer, primary_key=True, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    category = Column(String(50), nullable=False)  # LAB, VITAL, SOCIAL
    code = Column(String(100), nullable=False)  # LOINC or local code
    description = Column(String(255), nullable=False)
    value_text = Column(String(255), nullable=True)
    value_numeric = Column(Float, nullable=True)
    unit = Column(String(50), nullable=True)
    observed_date = Column(DateTime, nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="observations")
    patient = relationship("Patient", back_populates="observations")

class DiagnosticReport(Base):
    __tablename__ = "diagnostic_reports"
    id = Column(Integer, primary_key=True, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    title = Column(String(255), nullable=False)  # CT Scan, Ultrasound, etc.
    category = Column(String(50), nullable=False)  # CT, ULTRASOUND, MRI, XRAY
    findings = Column(Text, nullable=False)
    conclusion = Column(Text, nullable=True)
    report_date = Column(DateTime, nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="diagnostic_reports")
    patient = relationship("Patient", back_populates="diagnostic_reports")

class Procedure(Base):
    __tablename__ = "procedures"
    id = Column(Integer, primary_key=True, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    code = Column(String(50), nullable=False)  # CPT code
    description = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)  # COMPLETED, FAILED
    procedure_date = Column(DateTime, nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="procedures")
    patient = relationship("Patient", back_populates="procedures")

class OrganStatus(Base):
    __tablename__ = "organ_statuses"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    organ_name = Column(String(100), nullable=False)  # Right Kidney, Left Kidney, Liver, etc.
    status = Column(String(50), nullable=False)  # PRESENT, ABSENT, TRANSPLANTED, IMPAIRED
    verified_by_procedure_id = Column(Integer, ForeignKey("procedures.id"), nullable=True)
    source_report_id = Column(Integer, ForeignKey("diagnostic_reports.id"), nullable=True)
    recorded_date = Column(DateTime, nullable=False)

    # Relationships
    patient = relationship("Patient", back_populates="organ_statuses")
    procedure = relationship("Procedure")
    diagnostic_report = relationship("DiagnosticReport")

class Consent(Base):
    __tablename__ = "consents"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    granted_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    granted_to_hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    access_scope = Column(String(100), nullable=False)  # READ_ALL, READ_TIMELINE, READ_ORGAN_STATUS
    status = Column(String(50), default="ACTIVE")  # ACTIVE, EXPIRED, REVOKED
    expiration_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    patient = relationship("Patient", back_populates="consents")
    user = relationship("User", foreign_keys=[granted_to_user_id])
    hospital = relationship("Hospital", foreign_keys=[granted_to_hospital_id])

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    action = Column(String(100), nullable=False)  # READ, WRITE, UPDATE, DELETE
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(Integer, nullable=True)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    reason = Column(String(255), nullable=True)

    # Relationships
    user = relationship("User")
    patient = relationship("Patient")
    hospital = relationship("Hospital")

class AnomalyCase(Base):
    __tablename__ = "anomaly_cases"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    organ_name = Column(String(100), nullable=False)
    current_status = Column(String(50), nullable=False)
    previous_status = Column(String(50), nullable=False)
    risk_score = Column(Integer, nullable=False)
    risk_category = Column(String(50), nullable=False)  # NORMAL, REVIEW, HIGH_RISK
    reasons = Column(JSON, nullable=False)  # List of strings
    status = Column(String(50), default="PENDING_REVIEW")  # PENDING_REVIEW, INVESTIGATING, RESOLVED_NORMAL, RESOLVED_ANOMALY
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="anomaly_cases")
    assigned_to = relationship("User", foreign_keys=[assigned_to_user_id])
    evidence_records = relationship("EvidenceRecord", back_populates="anomaly_case", cascade="all, delete-orphan")

class EvidenceRecord(Base):
    __tablename__ = "evidence_records"
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("anomaly_cases.id"), nullable=False)
    type = Column(String(50), nullable=False)  # PROCEDURE, REPORT, CONSENT, HOSPITAL_RECORD, TIMELINE
    description = Column(String(255), nullable=False)
    reference_id = Column(String(100), nullable=True)
    is_supporting = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    anomaly_case = relationship("AnomalyCase", back_populates="evidence_records")
