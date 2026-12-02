import datetime
import uuid
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class OrganStatus(Base, CommonMixin):
    __tablename__ = "organ_statuses"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Organ name: RIGHT_KIDNEY, LEFT_KIDNEY, LIVER, HEART, RIGHT_LUNG, LEFT_LUNG, PANCREAS
    organ = Column(String(50), nullable=False, index=True)
    
    # Status: PRESENT, ABSENT, ABNORMAL, TRANSPLANTED, POST_OPERATIVE, UNKNOWN, NEEDS_REVIEW
    status = Column(String(50), nullable=False, index=True)
    
    event_date = Column(DateTime(timezone=True), nullable=False, index=True)
    recorded_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    confidence = Column(Float, default=1.0, nullable=True) # 0.0 - 1.0 confidence score
    notes = Column(Text, nullable=True)
    
    evidence_record_id = Column(UUID(as_uuid=True), ForeignKey("evidence_records.id", ondelete="SET NULL"), nullable=True)
    source_report_id = Column(UUID(as_uuid=True), ForeignKey("diagnostic_reports.id", ondelete="SET NULL"), nullable=True)
    verified_procedure_id = Column(UUID(as_uuid=True), ForeignKey("procedures.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="organ_statuses")
    hospital = relationship("Hospital", back_populates="organ_statuses")
    recorded_by = relationship("User", foreign_keys=[recorded_by_user_id])
    evidence_record = relationship("EvidenceRecord", foreign_keys=[evidence_record_id])
    source_report = relationship("DiagnosticReport", foreign_keys=[source_report_id])
    verified_procedure = relationship("Procedure", foreign_keys=[verified_procedure_id])
