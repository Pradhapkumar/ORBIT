import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, Text, JSON, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class Patient(Base, CommonMixin):
    __tablename__ = "patients"

    # Human-readable business identifier (e.g. PAT-2026-000001, PAT-1001)
    patient_id = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, unique=True)
    
    first_name = Column(String(100), nullable=False, index=True)
    last_name = Column(String(100), nullable=False, index=True)
    date_of_birth = Column(String(50), nullable=False)
    gender = Column(String(20), nullable=False) # MALE, FEMALE, OTHER
    blood_group = Column(String(10), nullable=False, default="UNKNOWN") # A+, A-, B+, B-, AB+, AB-, O+, O-
    
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)
    emergency_contact = Column(JSON, nullable=True) # { "name": "...", "relation": "...", "phone": "..." }
    
    allergies = Column(JSON, default=list, nullable=False) # list of allergy strings or objects
    key_conditions = Column(JSON, default=list, nullable=False) # list of key medical conditions
    
    risk_status = Column(String(50), default="NORMAL", nullable=False) # NORMAL, REVIEW_REQUIRED, HIGH_RISK
    current_hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="patient_profile")
    current_hospital = relationship("Hospital", foreign_keys=[current_hospital_id])
    identifiers = relationship("PatientIdentifier", back_populates="patient", cascade="all, delete-orphan")
    encounters = relationship("Encounter", back_populates="patient", cascade="all, delete-orphan")
    medical_events = relationship("MedicalEvent", back_populates="patient", cascade="all, delete-orphan")
    organ_statuses = relationship("OrganStatus", back_populates="patient", cascade="all, delete-orphan")
    consents = relationship("Consent", back_populates="patient", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="patient")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

class PatientIdentifier(Base, CommonMixin):
    __tablename__ = "patient_identifiers"

    patient_id_ref = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    identifier_type = Column(String(50), nullable=False) # MRN, NATIONAL_ID, PASSPORT, DRIVERS_LICENSE, ABDM_ABHA
    identifier_value = Column(String(100), nullable=False, index=True)
    issuer = Column(String(100), nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="identifiers")
