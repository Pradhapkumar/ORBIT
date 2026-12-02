"""
ORBIT Phase 4 — Per-modality confidence breakdown.

Produces a structured ConfidenceBreakdown showing individual modality
confidence values and an overall weighted score.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional

from backend.app.ai.multimodal.modality import UncertaintyLevel, score_to_uncertainty


MODALITY_WEIGHTS = {
    "text":     0.35,
    "image":    0.20,
    "timeline": 0.25,
    "evidence": 0.20,
}


@dataclass
class ConfidenceBreakdown:
    text_confidence:     Optional[float] = None   # 0.0 – 1.0
    image_confidence:    Optional[float] = None
    timeline_confidence: Optional[float] = None
    evidence_confidence: Optional[float] = None
    ml_anomaly_score:    Optional[float] = None   # raw ensemble score
    overall:             float = 0.0
    uncertainty:         UncertaintyLevel = UncertaintyLevel.INSUFFICIENT_EVIDENCE

    def to_dict(self) -> Dict:
        return {
            "text_confidence":     round(self.text_confidence * 100, 1) if self.text_confidence is not None else None,
            "image_confidence":    round(self.image_confidence * 100, 1) if self.image_confidence is not None else None,
            "timeline_confidence": round(self.timeline_confidence * 100, 1) if self.timeline_confidence is not None else None,
            "evidence_confidence": round(self.evidence_confidence * 100, 1) if self.evidence_confidence is not None else None,
            "ml_anomaly_score":    round(self.ml_anomaly_score * 100, 1) if self.ml_anomaly_score is not None else None,
            "overall_confidence":  round(self.overall * 100, 1),
            "uncertainty_level":   self.uncertainty,
            "label":               self._label(),
        }

    def _label(self) -> str:
        mapping = {
            UncertaintyLevel.HIGH_CONFIDENCE:       "HIGH CONFIDENCE ANOMALY" if self.overall >= 0.7 else "HIGH CONFIDENCE NORMAL",
            UncertaintyLevel.MEDIUM_CONFIDENCE:     "MEDIUM CONFIDENCE — REVIEW RECOMMENDED",
            UncertaintyLevel.LOW_CONFIDENCE:        "LOW CONFIDENCE — HUMAN REVIEW REQUIRED",
            UncertaintyLevel.INSUFFICIENT_EVIDENCE: "INSUFFICIENT EVIDENCE — CANNOT CLASSIFY",
        }
        return mapping.get(self.uncertainty, "UNKNOWN")


class ConfidenceEngine:
    """
    Combines per-modality confidence values into an overall weighted score.
    Clearly labeled as prototype model confidence.
    """

    @classmethod
    def compute(
        cls,
        text_confidence: Optional[float] = None,
        image_confidence: Optional[float] = None,
        timeline_confidence: Optional[float] = None,
        evidence_confidence: Optional[float] = None,
        ml_anomaly_score: Optional[float] = None,
    ) -> ConfidenceBreakdown:
        weighted_sum = 0.0
        total_weight = 0.0

        pairs = [
            ("text",     text_confidence,     MODALITY_WEIGHTS["text"]),
            ("image",    image_confidence,    MODALITY_WEIGHTS["image"]),
            ("timeline", timeline_confidence, MODALITY_WEIGHTS["timeline"]),
            ("evidence", evidence_confidence, MODALITY_WEIGHTS["evidence"]),
        ]

        for _, score, weight in pairs:
            if score is not None:
                weighted_sum += score * weight
                total_weight += weight

        overall = (weighted_sum / total_weight) if total_weight > 0 else 0.0

        # Blend ML score if available
        if ml_anomaly_score is not None and total_weight > 0:
            overall = overall * 0.75 + ml_anomaly_score * 0.25

        uncertainty = score_to_uncertainty(overall)

        return ConfidenceBreakdown(
            text_confidence=text_confidence,
            image_confidence=image_confidence,
            timeline_confidence=timeline_confidence,
            evidence_confidence=evidence_confidence,
            ml_anomaly_score=ml_anomaly_score,
            overall=min(overall, 1.0),
            uncertainty=uncertainty,
        )
