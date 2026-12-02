"""
ORBIT Phase 4 — Multimodal Provenance Tracker.

Records which models, versions, and datasets produced each AI result.
Every AI output must be traceable.
"""
from __future__ import annotations
import datetime
from typing import Any, Dict, List, Optional


ORBIT_PHASE4_VERSION = "4.0.0"


class ProvenanceRecord:
    """Immutable provenance attached to every Phase 4 AI result."""

    def __init__(
        self,
        models_used: List[Dict[str, str]],
        dataset_version: str = "synthetic_v2",
        analysis_type: str = "MULTIMODAL_FUSION",
        input_modalities: Optional[List[str]] = None,
        notes: Optional[str] = None,
    ):
        self.orbit_version    = ORBIT_PHASE4_VERSION
        self.models_used      = models_used   # [{name, version, type}]
        self.dataset_version  = dataset_version
        self.analysis_type    = analysis_type
        self.input_modalities = input_modalities or []
        self.analysis_timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.notes = notes

    def to_dict(self) -> Dict[str, Any]:
        return {
            "orbit_version":      self.orbit_version,
            "models_used":        self.models_used,
            "dataset_version":    self.dataset_version,
            "analysis_type":      self.analysis_type,
            "input_modalities":   self.input_modalities,
            "analysis_timestamp": self.analysis_timestamp,
            "notes":              self.notes,
            "disclaimer":         (
                "Prototype AI analysis. All results require authorized human review. "
                "Synthetic data only. Not clinically validated."
            ),
        }


# Pre-built provenance records for each analysis sub-system
PROVENANCE_CATALOG: Dict[str, List[Dict[str, str]]] = {
    "medical_nlp": [
        {"name": "MedicalNLPPipeline", "version": "v2.1", "type": "NLP"},
    ],
    "anomaly_ensemble": [
        {"name": "IsolationForest",    "version": "sklearn-1.3", "type": "ANOMALY"},
        {"name": "LocalOutlierFactor", "version": "sklearn-1.3", "type": "ANOMALY"},
        {"name": "OneClassSVM",        "version": "sklearn-1.3", "type": "ANOMALY"},
        {"name": "HybridEnsemble",     "version": "v2.0",        "type": "ENSEMBLE"},
    ],
    "image_comparison": [
        {"name": "OpenCV_SSIM",        "version": "4.x",         "type": "IMAGE"},
        {"name": "ImageComparator",    "version": "v1.0",        "type": "IMAGE"},
    ],
    "predictive": [
        {"name": "RandomForest",       "version": "sklearn-1.3", "type": "PREDICTIVE"},
        {"name": "LogisticRegression", "version": "sklearn-1.3", "type": "PREDICTIVE"},
        {"name": "GradientBoosting",   "version": "sklearn-1.3", "type": "PREDICTIVE"},
    ],
    "multimodal_fusion": [
        {"name": "EvidenceFusionEngine", "version": "v1.0",      "type": "FUSION"},
    ],
    "copilot": [
        {"name": "GroundedCopilot", "version": "v2.1", "type": "COPILOT"},
    ],
}


def build_provenance(
    analysis_type: str,
    input_modalities: Optional[List[str]] = None,
) -> ProvenanceRecord:
    models = PROVENANCE_CATALOG.get(analysis_type, [
        {"name": "ORBIT_AI", "version": ORBIT_PHASE4_VERSION, "type": "GENERIC"}
    ])
    return ProvenanceRecord(
        models_used=models,
        analysis_type=analysis_type.upper(),
        input_modalities=input_modalities or [],
    )
