import uuid
from sqlalchemy import Column, String, Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class Hospital(Base, CommonMixin):
    __tablename__ = "hospitals"

    code = Column(String(50), unique=True, index=True, nullable=False) # e.g. HOSP-001
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False) # City, State
    address = Column(Text, nullable=True)
    contact_email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    facility_type = Column(String(100), default="GENERAL_HOSPITAL", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    users = relationship("User", back_populates="hospital", foreign_keys="User.hospital_id")
    encounters = relationship("Encounter", back_populates="hospital")
    medical_events = relationship("MedicalEvent", back_populates="hospital")
    organ_statuses = relationship("OrganStatus", back_populates="hospital")
    consents_requested = relationship("Consent", back_populates="requesting_hospital")

class HospitalUser(Base, CommonMixin):
    __tablename__ = "hospital_users"

    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    department = Column(String(100), nullable=True)
    title = Column(String(100), nullable=True)
