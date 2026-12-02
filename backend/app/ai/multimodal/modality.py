"""
ORBIT Phase 4 — Modality definitions and MultimodalItem dataclass.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
import datetime


class Modality(str, Enum):
    TEXT        = "TEXT"
    IMAGE       = "IMAGE"
    LAB         = "LAB"
    PDF         = "PDF"
    OBSERVATION = "OBSERVATION"
    TIMELINE    = "TIMELINE"
    CONSENT     = "CONSENT"
    AUDIT       = "AUDIT"
    PROCEDURE   = "PROCEDURE"
    STRUCTURED  = "STRUCTURED"


class SourceType(str, Enum):
    ENCOUNTER = "ENCOUNTER"
    UPLOAD    = "UPLOAD"
    LAB       = "LAB"
    IMAGING   = "IMAGING"
    EXTERNAL  = "EXTERNAL"
    SYNTHETIC = "SYNTHETIC"


@dataclass
class MultimodalItem:
    """
    A single normalized unit of multimodal evidence.
    All fields are plain Python types — no SQLAlchemy dependency.
    """
    id: str
    patient_id: str
    modality: Modality
    source_type: SourceType
    timestamp: Optional[str]                    # ISO-8601
    content_text: Optional[str] = None
    content_reference: Optional[str] = None     # file path or URL
    extracted_entities: List[Dict[str, Any]] = field(default_factory=list)

    # Confidence breakdown
    confidence_text: Optional[float] = None
    confidence_image: Optional[float] = None
    confidence_timeline: Optional[float] = None
    confidence_overall: Optional[float] = None

    # Provenance
    model_name: Optional[str] = None
    model_version: Optional[str] = None
    hospital_id: Optional[str] = None
    case_id: Optional[str] = None
    source_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "modality": self.modality,
            "source_type": self.source_type,
            "timestamp": self.timestamp,
            "content_text": self.content_text,
            "content_reference": self.content_reference,
            "extracted_entities": self.extracted_entities,
            "confidence_text": self.confidence_text,
            "confidence_image": self.confidence_image,
            "confidence_timeline": self.confidence_timeline,
            "confidence_overall": self.confidence_overall,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "hospital_id": self.hospital_id,
            "case_id": self.case_id,
            "source_id": self.source_id,
        }


# Uncertainty levels
class UncertaintyLevel(str, Enum):
    HIGH_CONFIDENCE      = "HIGH_CONFIDENCE"
    MEDIUM_CONFIDENCE    = "MEDIUM_CONFIDENCE"
    LOW_CONFIDENCE       = "LOW_CONFIDENCE"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


def score_to_uncertainty(score: float) -> UncertaintyLevel:
    """Convert a 0–1 confidence score to an uncertainty level."""
    if score >= 0.80:
        return UncertaintyLevel.HIGH_CONFIDENCE
    elif score >= 0.60:
        return UncertaintyLevel.MEDIUM_CONFIDENCE
    elif score >= 0.35:
        return UncertaintyLevel.LOW_CONFIDENCE
    else:
        return UncertaintyLevel.INSUFFICIENT_EVIDENCE
