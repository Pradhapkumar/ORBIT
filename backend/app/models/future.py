import datetime
import uuid
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from backend.app.models.base import Base, CommonMixin

class EvidenceRecord(Base, CommonMixin):
    """
    Evidence backing organ statuses or clinical changes.
    """
    __tablename__ = "evidence_records"

    case_id = Column(UUID(as_uuid=True), ForeignKey("anomaly_cases.id", ondelete="CASCADE"), nullable=True)
    evidence_type = Column(String(50), nullable=False) # PROCEDURE, REPORT, CONSENT, HOSPITAL_RECORD, TIMELINE
    description = Column(String(255), nullable=False)
    reference_id = Column(String(100), nullable=True)
    is_supporting = Column(Boolean, default=True, nullable=False)
    source_node = Column(String(100), nullable=True)

    # Relationships
    case = relationship("AnomalyCase", back_populates="evidence_records")

class AnomalyCase(Base, CommonMixin):
    """
    Future-ready case management for unexplained clinical discrepancies
    and regulatory reviews.
    """
    __tablename__ = "anomaly_cases"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    organ = Column(String(50), nullable=False)
    current_status = Column(String(50), nullable=False)
    previous_status = Column(String(50), nullable=False)
    risk_score = Column(Integer, default=0, nullable=False) # 0 - 100
    risk_category = Column(String(50), default="NORMAL", nullable=False) # NORMAL, REVIEW_REQUIRED, HIGH_RISK
    reasons = Column(JSON, default=list, nullable=False)
    status = Column(String(50), default="PENDING_REVIEW", nullable=False) # PENDING_REVIEW, INVESTIGATING, RESOLVED_NORMAL, RESOLVED_ANOMALY
    assigned_to_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    patient = relationship("Patient")
    assigned_to = relationship("User", foreign_keys=[assigned_to_user_id])
    evidence_records = relationship("EvidenceRecord", back_populates="case", cascade="all, delete-orphan")

class AIAnalysisResult(Base, CommonMixin):
    """
    Future-ready storage for Phase 2 AI Model analysis results (Isolation Forest, NLP entity links, Risk scores).
    """
    __tablename__ = "ai_analysis_results"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    model_version = Column(String(50), default="v1-stub", nullable=False)
    analysis_type = Column(String(50), nullable=False) # TIMELINE_DISCREPANCY, ISOLATION_FOREST, SEMANTIC_MATCH
    raw_output = Column(JSON, nullable=False)
    confidence_score = Column(Integer, default=100, nullable=False)


# ============================================================
# PHASE 4 MODELS
# ============================================================

class MultimodalEvidenceItem(Base, CommonMixin):
    """
    Phase 4: Multimodal evidence item — text, image, lab, PDF, structured.
    Links to a patient (required) and optionally to a case.
    """
    __tablename__ = "multimodal_evidence_items"

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    case_id    = Column(UUID(as_uuid=True), ForeignKey("anomaly_cases.id", ondelete="SET NULL"), nullable=True)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True)

    source_type      = Column(String(50), nullable=False)   # ENCOUNTER, UPLOAD, LAB, IMAGING, EXTERNAL
    source_id        = Column(String(100), nullable=True)   # FK to source record (str reference)
    modality         = Column(String(30), nullable=False)   # TEXT, IMAGE, LAB, PDF, OBSERVATION, TIMELINE, CONSENT, AUDIT
    timestamp        = Column(DateTime(timezone=True), nullable=True)
    content_text     = Column(Text, nullable=True)          # extracted / raw text
    content_reference = Column(String(255), nullable=True)  # file path / URL for non-text
    extracted_entities = Column(JSON, nullable=True)        # NLP-extracted structured entities

    # Per-modality confidence breakdown
    confidence_text     = Column(Float, nullable=True)
    confidence_image    = Column(Float, nullable=True)
    confidence_timeline = Column(Float, nullable=True)
    confidence_overall  = Column(Float, nullable=True)

    # Provenance
    model_name    = Column(String(100), nullable=True)
    model_version = Column(String(50), nullable=True)
    provenance    = Column(JSON, nullable=True)   # arbitrary JSON provenance blob

    # Relationships
    patient = relationship("Patient")


class HealthTrend(Base, CommonMixin):
    """
    Phase 4: Computed health trend for a specific biomarker / lab code for a patient.
    """
    __tablename__ = "health_trends"

    patient_id   = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    biomarker    = Column(String(100), nullable=False, index=True)  # e.g. CREATININE, HB, GLUCOSE
    unit         = Column(String(50), nullable=True)
    direction    = Column(String(30), nullable=False, default="STABLE")  # STABLE, INCREASING, DECREASING, FLUCTUATING
    slope        = Column(Float, nullable=True)
    observations = Column(JSON, nullable=False, default=list)  # [{date, value}]
    n_obs        = Column(Integer, default=0, nullable=False)
    confidence   = Column(Float, default=0.0, nullable=False)
    computed_at  = Column(DateTime(timezone=True), nullable=False, default=datetime.datetime.utcnow)

    patient = relationship("Patient")


class CareGap(Base, CommonMixin):
    """
    Phase 4: Detected care gap — missed follow-up, overdue monitoring, etc.
    """
    __tablename__ = "care_gaps"

    patient_id  = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    gap_type    = Column(String(80), nullable=False)  # MISSED_FOLLOWUP, MONITORING_OVERDUE, POST_PROCEDURE_GAP, REPEATED_ABNORMAL_UNRERESOLVED
    description = Column(Text, nullable=False)
    severity    = Column(String(30), default="MEDIUM", nullable=False)  # LOW, MEDIUM, HIGH
    reference_event_id = Column(String(100), nullable=True)
    due_date    = Column(DateTime(timezone=True), nullable=True)
    resolved    = Column(Boolean, default=False, nullable=False)

    patient = relationship("Patient")


class PredictionResult(Base, CommonMixin):
    """
    Phase 4: Predictive model output for a patient.
    """
    __tablename__ = "prediction_results"

    patient_id      = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    prediction_type = Column(String(80), nullable=False)  # FOLLOWUP_RISK, INCONSISTENCY_RISK, DETERIORATION_TREND, DATA_QUALITY_RISK
    risk_level      = Column(String(20), nullable=False, default="LOW")  # LOW, MODERATE, HIGH
    score           = Column(Float, nullable=True)
    features_used   = Column(JSON, nullable=True)
    explanation     = Column(JSON, nullable=True)   # [{feature, contribution, direction}]
    model_name      = Column(String(100), nullable=True)
    model_version   = Column(String(50), nullable=True)
    computed_at     = Column(DateTime(timezone=True), nullable=False, default=datetime.datetime.utcnow)

    patient = relationship("Patient")


class ModelRegistry(Base, CommonMixin):
    """
    Phase 4: Central registry of all AI models used in ORBIT.
    """
    __tablename__ = "model_registry"

    model_name       = Column(String(100), nullable=False, unique=True, index=True)
    version          = Column(String(50), nullable=False)
    model_type       = Column(String(80), nullable=False)  # NLP, ANOMALY_DETECTION, PREDICTIVE, IMAGE, FUSION, COPILOT
    provider         = Column(String(100), nullable=True)  # sklearn, opencv, openai, local
    purpose          = Column(Text, nullable=True)
    modalities       = Column(JSON, default=list, nullable=False)  # [TEXT, IMAGE, LAB, ...]
    training_source  = Column(String(100), nullable=True)  # synthetic_v2, clinical_bert, etc.
    dataset_version  = Column(String(50), nullable=True)
    enabled          = Column(Boolean, default=True, nullable=False)
    performance_meta = Column(JSON, nullable=True)  # {precision, recall, f1, ...}


class DatasetVersion(Base, CommonMixin):
    """
    Phase 4: Versioned synthetic dataset tracking for benchmark reproducibility.
    """
    __tablename__ = "dataset_versions"

    version          = Column(String(50), nullable=False, unique=True, index=True)
    generation_seed  = Column(Integer, nullable=True)
    scenario_distribution = Column(JSON, nullable=True)  # {NORMAL: 60, HIGH_RISK: 20, ...}
    train_size       = Column(Integer, default=0, nullable=False)
    validation_size  = Column(Integer, default=0, nullable=False)
    test_size        = Column(Integer, default=0, nullable=False)
    total_patients   = Column(Integer, default=0, nullable=False)
    notes            = Column(Text, nullable=True)
