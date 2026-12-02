import datetime
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class Consent(Base, CommonMixin):
    __tablename__ = "consents"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    requesting_hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    granted_to_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Scopes: PROFILE, MEDICAL_HISTORY, ORGAN_HISTORY, REPORTS, FULL_AUTHORIZED_HISTORY
    requested_scope = Column(String(50), nullable=False, default="FULL_AUTHORIZED_HISTORY")
    purpose = Column(String(255), nullable=False, default="Clinical Care & Treatment Verification")
    
    # Status: PENDING, GRANTED, DENIED, REVOKED, EXPIRED
    status = Column(String(50), nullable=False, default="GRANTED", index=True)
    
    granted_at = Column(DateTime(timezone=True), default=lambda: datetime.datetime.now(datetime.timezone.utc), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    revocation_reason = Column(String(255), nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="consents")
    requesting_hospital = relationship("Hospital", back_populates="consents_requested", foreign_keys=[requesting_hospital_id])
    granted_to_user = relationship("User", foreign_keys=[granted_to_user_id])
    events = relationship("ConsentEvent", back_populates="consent", cascade="all, delete-orphan")

class ConsentEvent(Base, CommonMixin):
    __tablename__ = "consent_events"

    consent_id = Column(UUID(as_uuid=True), ForeignKey("consents.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(50), nullable=False) # GRANTED, REVOKED, EXPIRED, SCOPE_UPDATED
    actor_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    consent = relationship("Consent", back_populates="events")
    actor = relationship("User", foreign_keys=[actor_user_id])
