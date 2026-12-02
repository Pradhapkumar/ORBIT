import datetime
import uuid
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class Encounter(Base, CommonMixin):
    __tablename__ = "encounters"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    encounter_type = Column(String(50), nullable=False) # OUTPATIENT, INPATIENT, EMERGENCY, SURGERY, CONSULTATION
    start_date = Column(DateTime(timezone=True), nullable=False, index=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    reason = Column(String(255), nullable=True)
    status = Column(String(50), default="COMPLETED", nullable=False)

    # Relationships
    patient = relationship("Patient", back_populates="encounters")
    hospital = relationship("Hospital", back_populates="encounters")
    doctor = relationship("User", foreign_keys=[doctor_id])
    diagnoses = relationship("Diagnosis", back_populates="encounter", cascade="all, delete-orphan")
    medications = relationship("Medication", back_populates="encounter", cascade="all, delete-orphan")
    observations = relationship("Observation", back_populates="encounter", cascade="all, delete-orphan")
    diagnostic_reports = relationship("DiagnosticReport", back_populates="encounter", cascade="all, delete-orphan")
    procedures = relationship("Procedure", back_populates="encounter", cascade="all, delete-orphan")

class Diagnosis(Base, CommonMixin):
    __tablename__ = "diagnoses"

    encounter_id = Column(UUID(as_uuid=True), ForeignKey("encounters.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    
    code = Column(String(50), nullable=False, index=True) # ICD-10 code
    description = Column(String(255), nullable=False)
    status = Column(String(50), default="ACTIVE", nullable=False) # ACTIVE, RESOLVED, CHRONIC
    diagnosed_date = Column(DateTime(timezone=True), nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="diagnoses")

class Medication(Base, CommonMixin):
    __tablename__ = "medications"

    encounter_id = Column(UUID(as_uuid=True), ForeignKey("encounters.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    
    name = Column(String(255), nullable=False)
    dosage = Column(String(100), nullable=False)
    frequency = Column(String(100), nullable=False)
    route = Column(String(50), default="ORAL", nullable=False)
    status = Column(String(50), default="ACTIVE", nullable=False) # ACTIVE, COMPLETED, DISCONTINUED
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    encounter = relationship("Encounter", back_populates="medications")

class Allergy(Base, CommonMixin):
    __tablename__ = "allergies"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    allergen = Column(String(255), nullable=False)
    severity = Column(String(50), default="MILD", nullable=False) # MILD, MODERATE, SEVERE
    reaction = Column(String(255), nullable=True)
    status = Column(String(50), default="ACTIVE", nullable=False)

class Observation(Base, CommonMixin):
    __tablename__ = "observations"

    encounter_id = Column(UUID(as_uuid=True), ForeignKey("encounters.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    
    category = Column(String(50), nullable=False) # LAB, VITAL, EXAM, SOCIAL
    code = Column(String(100), nullable=False) # LOINC code or local code
    description = Column(String(255), nullable=False)
    value_text = Column(String(255), nullable=True)
    value_numeric = Column(Float, nullable=True)
    unit = Column(String(50), nullable=True)
    observed_date = Column(DateTime(timezone=True), nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="observations")

class DiagnosticReport(Base, CommonMixin):
    __tablename__ = "diagnostic_reports"

    encounter_id = Column(UUID(as_uuid=True), ForeignKey("encounters.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    
    title = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False) # CT, ULTRASOUND, MRI, XRAY, PATHOLOGY
    findings = Column(Text, nullable=False)
    conclusion = Column(Text, nullable=True)
    report_date = Column(DateTime(timezone=True), nullable=False)

    # Relationships
    encounter = relationship("Encounter", back_populates="diagnostic_reports")

class Procedure(Base, CommonMixin):
    __tablename__ = "procedures"

    encounter_id = Column(UUID(as_uuid=True), ForeignKey("encounters.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    
    code = Column(String(50), nullable=False, index=True) # CPT code
    description = Column(String(255), nullable=False)
    category = Column(String(50), default="SURGICAL", nullable=False)
    status = Column(String(50), default="COMPLETED", nullable=False)
    procedure_date = Column(DateTime(timezone=True), nullable=False)
    notes = Column(Text, nullable=True)

    # Relationships
    encounter = relationship("Encounter", back_populates="procedures")

class MedicalEvent(Base, CommonMixin):
    """
    Unified longitudinal medical-event concept representing any clinical milestone
    across multiple hospitals.
    """
    __tablename__ = "medical_events"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    event_type = Column(String(50), nullable=False, index=True) # VISIT, DIAGNOSIS, MEDICATION, LAB, IMAGING, PROCEDURE, ADMISSION, DISCHARGE, ORGAN_STATUS, OTHER
    event_date = Column(DateTime(timezone=True), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    source = Column(String(100), default="HOSPITAL_EMR", nullable=False)
    source_record_id = Column(String(100), nullable=True)
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    metadata_json = Column(JSON, nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="medical_events")
    hospital = relationship("Hospital", back_populates="medical_events")
    created_by = relationship("User", foreign_keys=[created_by_user_id])
