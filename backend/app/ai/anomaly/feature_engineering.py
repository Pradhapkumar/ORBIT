from typing import Dict, Any, List
import numpy as np

class FeatureExtractor:
    """
    Extracts tabular numerical feature vectors from patient clinical timelines
    for machine learning anomaly detection.
    """

    FEATURE_NAMES = [
        "organ_status_change",
        "procedure_present",
        "consent_present",
        "supporting_evidence_count",
        "timeline_gap_days",
        "conflicting_records_count",
        "cross_hospital_conflicts",
        "record_edit_count",
        "data_completeness",
        "semantic_conflict_score"
    ]

    @classmethod
    def extract_features(cls, patient_context: Dict[str, Any]) -> np.ndarray:
        """
        Converts a patient timeline context dictionary into a 1D NumPy float vector.
        """
        f_vec = [
            float(patient_context.get("organ_status_change", 0)),
            float(patient_context.get("procedure_present", 0)),
            float(patient_context.get("consent_present", 0)),
            float(patient_context.get("supporting_evidence_count", 0)),
            float(min(3650, patient_context.get("timeline_gap_days", 0))) / 365.0, # Scaled years
            float(patient_context.get("conflicting_records_count", 0)),
            float(patient_context.get("cross_hospital_conflicts", 0)),
            float(patient_context.get("record_edit_count", 0)),
            float(patient_context.get("data_completeness", 1.0)),
            float(patient_context.get("semantic_conflict_score", 0.0))
        ]
        return np.array(f_vec, dtype=np.float32)

    @classmethod
    def batch_extract(cls, contexts: List[Dict[str, Any]]) -> np.ndarray:
        return np.array([cls.extract_features(c) for c in contexts], dtype=np.float32)
