import datetime
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class AuditLog(Base, CommonMixin):
    """
    Append-only audit trail logging all sensitive queries, record views, 
    data alterations, and consent modifications.
    """
    __tablename__ = "audit_logs"

    actor_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True, index=True)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="SET NULL"), nullable=True, index=True)
    
    action = Column(String(100), nullable=False, index=True) # PATIENT_VIEWED, MEDICAL_RECORD_CREATED, ORGAN_STATUS_UPDATED, CONSENT_GRANTED, etc.
    entity_type = Column(String(100), nullable=False, index=True) # Patient, Encounter, OrganStatus, Consent, etc.
    entity_id = Column(String(100), nullable=True)
    
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)
    reason = Column(Text, nullable=True)
    
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(255), nullable=True)

    # Relationships
    actor_user = relationship("User", back_populates="audit_logs", foreign_keys=[actor_user_id])
    patient = relationship("Patient", back_populates="audit_logs", foreign_keys=[patient_id])
    hospital = relationship("Hospital", foreign_keys=[hospital_id])
