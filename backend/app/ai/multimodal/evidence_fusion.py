"""
ORBIT Phase 4 — Multimodal Evidence Fusion Engine.

Combines clinical text, structured events, imaging signals, lab trends,
procedures, consent, timeline, and audit into a unified evidence picture.

KEY PRINCIPLE:
  - Structured records are the source of truth
  - AI assists with fusion and pattern recognition
  - Output is always grounded in traceable evidence items
  - Never autonomously diagnoses or makes legal conclusions
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from backend.app.ai.multimodal.confidence import ConfidenceEngine
from backend.app.ai.multimodal.provenance import build_provenance


# ---------------------------------------------------------------------------
# Fusion constants
# ---------------------------------------------------------------------------

TEXT_CONFLICT_WEIGHT    = 0.30
IMAGE_CHANGE_WEIGHT     = 0.20
ORGAN_CHANGE_WEIGHT     = 0.25
NO_PROCEDURE_WEIGHT     = 0.20
NO_CONSENT_WEIGHT       = 0.10
TEMPORAL_GAP_WEIGHT     = 0.15
CROSS_HOSPITAL_WEIGHT   = 0.15
DATA_COMPLETENESS_BONUS = -0.10  # lower risk when data is complete


class MultimodalFusionEngine:
    """
    Core Phase 4 multimodal evidence fusion.

    Takes pre-processed evidence signals from all modalities and produces
    a fused anomaly assessment with per-modality confidence.
    """

    @classmethod
    def fuse(
        cls,
        patient_id: str,
        organ: str,
        organ_status_change: bool,
        previous_status: str,
        current_status: str,
        # Text / NLP signals
        text_confirms_change: Optional[bool] = None,
        text_negates_change: Optional[bool] = None,
        text_uncertainty: Optional[bool] = None,
        nlp_entities: Optional[List[Dict]] = None,
        # Imaging signals
        image_comparison_result: Optional[str] = None,   # CONSISTENT, POTENTIAL_CHANGE, UNCERTAIN, NOT_AVAILABLE
        image_confidence: Optional[float] = None,
        # Structured signals
        procedure_found: bool = False,
        consent_found: bool = False,
        supporting_evidence_count: int = 0,
        # Temporal / cross-hospital
        temporal_gap_days: int = 0,
        cross_hospital_conflict: bool = False,
        lab_change_detected: bool = False,
        # Data quality
        data_completeness: float = 0.5,   # 0–1
    ) -> Dict[str, Any]:
        """
        Returns a fused multimodal analysis dict.
        """
        score = 0.0
        reasons = []
        supporting = []
        contradicting = []

        # ---- ORGAN STATUS CHANGE ----
        if organ_status_change:
            score += ORGAN_CHANGE_WEIGHT
            reasons.append(f"Organ status changed: {previous_status} → {current_status}.")

        # ---- PROCEDURE / CONSENT ----
        if organ_status_change:
            if not procedure_found:
                score += NO_PROCEDURE_WEIGHT
                contradicting.append("No matching surgical procedure record found.")
            else:
                score -= 0.12
                supporting.append("Corresponding surgical procedure record is present.")

            if not consent_found:
                score += NO_CONSENT_WEIGHT
                contradicting.append("No active patient consent document found.")
            else:
                score -= 0.05
                supporting.append("Active patient consent is documented.")

        # ---- TEXT / NLP ----
        text_conf = None
        if text_confirms_change is not None:
            if text_confirms_change:
                score -= TEXT_CONFLICT_WEIGHT * 0.5
                supporting.append("Clinical text confirms the documented change.")
                text_conf = 0.90
            elif text_negates_change:
                score += TEXT_CONFLICT_WEIGHT
                contradicting.append("Clinical text does not document this change.")
                text_conf = 0.85
            elif text_uncertainty:
                score += TEXT_CONFLICT_WEIGHT * 0.3
                contradicting.append("Clinical text is ambiguous about the status change.")
                text_conf = 0.55

        # ---- IMAGING ----
        img_conf = image_confidence
        if image_comparison_result:
            if image_comparison_result == "CONSISTENT":
                score -= IMAGE_CHANGE_WEIGHT * 0.5
                supporting.append("Imaging comparison is consistent with documented status.")
                img_conf = img_conf or 0.82
            elif image_comparison_result == "POTENTIAL_CHANGE":
                score += IMAGE_CHANGE_WEIGHT
                contradicting.append("Imaging shows potential visual difference.")
                img_conf = img_conf or 0.75
            elif image_comparison_result == "UNCERTAIN":
                score += IMAGE_CHANGE_WEIGHT * 0.3
                contradicting.append("Imaging comparison inconclusive — human review required.")
                img_conf = img_conf or 0.45

        # ---- TEMPORAL GAP ----
        if temporal_gap_days > 180:
            score += TEMPORAL_GAP_WEIGHT
            reasons.append(f"Unexplained temporal gap: {temporal_gap_days} days.")

        # ---- CROSS-HOSPITAL CONFLICT ----
        if cross_hospital_conflict:
            score += CROSS_HOSPITAL_WEIGHT
            contradicting.append("Cross-hospital integrity check detected conflicting records.")

        # ---- DATA COMPLETENESS ----
        score += DATA_COMPLETENESS_BONUS * data_completeness

        # ---- SUPPORTING EVIDENCE ----
        if supporting_evidence_count >= 3:
            score -= 0.08
            supporting.append(f"{supporting_evidence_count} supporting evidence records on file.")

        # ---- CLAMP ----
        score = max(0.0, min(1.0, score))

        # ---- TIMELINE CONFIDENCE ----
        timeline_conf = 0.9 if temporal_gap_days == 0 else max(0.4, 0.9 - (temporal_gap_days / 1000))

        # ---- EVIDENCE CONFIDENCE ----
        evid_conf = min(1.0, 0.5 + supporting_evidence_count * 0.1)

        # ---- CONFIDENCE BREAKDOWN ----
        confidence = ConfidenceEngine.compute(
            text_confidence=text_conf,
            image_confidence=img_conf,
            timeline_confidence=timeline_conf,
            evidence_confidence=evid_conf,
            ml_anomaly_score=score,
        )

        # ---- CLASSIFICATION ----
        risk_score = int(score * 100)
        if risk_score >= 70:
            classification = "HIGH_RISK_ANOMALY"
            risk_category  = "HIGH_RISK"
        elif risk_score >= 40:
            classification = "REVIEW_REQUIRED"
            risk_category  = "REVIEW_REQUIRED"
        else:
            classification = "NORMAL"
            risk_category  = "NORMAL"

        provenance = build_provenance(
            analysis_type="multimodal_fusion",
            input_modalities=cls._active_modalities(
                text_conf, img_conf, procedure_found, consent_found
            ),
        )

        return {
            "patient_id":          patient_id,
            "organ":               organ,
            "organ_status_change": organ_status_change,
            "previous_status":     previous_status,
            "current_status":      current_status,
            "classification":      classification,
            "risk_category":       risk_category,
            "risk_score":          risk_score,
            "fusion_score":        round(score, 4),
            "reasons":             reasons,
            "supporting_evidence": supporting,
            "contradicting_evidence": contradicting,
            "confidence_breakdown": confidence.to_dict(),
            "provenance":          provenance.to_dict(),
            "recommendation":      cls._recommendation(risk_score),
            "disclaimer":          (
                "Prototype multimodal AI fusion. All findings require authorized human review. "
                "ORBIT AI does not diagnose, make legal determinations, or confirm organ theft."
            ),
        }

    @classmethod
    def _active_modalities(
        cls,
        text_conf: Optional[float],
        image_conf: Optional[float],
        procedure: bool,
        consent: bool,
    ) -> List[str]:
        mods = ["TIMELINE", "STRUCTURED"]
        if text_conf is not None:
            mods.append("TEXT")
        if image_conf is not None:
            mods.append("IMAGE")
        if procedure:
            mods.append("PROCEDURE")
        if consent:
            mods.append("CONSENT")
        return mods

    @classmethod
    def _recommendation(cls, risk_score: int) -> str:
        if risk_score >= 70:
            return "Initiate formal regulatory investigation. Require all source documents from involved hospitals."
        elif risk_score >= 40:
            return "Request additional clinical documentation and perform cross-hospital record verification."
        else:
            return "No immediate action required. Continue routine monitoring."
