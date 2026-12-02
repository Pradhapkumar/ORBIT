import pytest
import numpy as np
from backend.app.ai.anomaly.feature_engineering import FeatureExtractor
from backend.app.ai.anomaly.isolation_forest import IsolationForestDetector
from backend.app.ai.anomaly.ensemble import EnsembleAnomalyDetector
from backend.app.ai.anomaly.risk_scoring import TransparentRiskEngine
from backend.app.ai.anomaly.hybrid_engine import HybridClinicalIntelligenceEngine

def test_feature_engineering():
    context = {
        "organ_status_change": 1,
        "procedure_present": 0,
        "consent_present": 0,
        "supporting_evidence_count": 2,
        "timeline_gap_days": 730,
        "conflicting_records_count": 0,
        "cross_hospital_conflicts": 1,
        "record_edit_count": 0,
        "data_completeness": 0.8,
        "semantic_conflict_score": 0.9
    }
    vec = FeatureExtractor.extract_features(context)
    assert isinstance(vec, np.ndarray)
    assert len(vec) == 10
    assert vec[0] == 1.0
    assert vec[1] == 0.0

def test_isolation_forest_and_ensemble_anomaly_scoring():
    # Synthetic normal & anomaly samples
    X_train = np.array([
        [0, 0, 1, 5, 1.0, 0, 0, 0, 1.0, 0.0],
        [0, 0, 1, 4, 0.8, 0, 0, 0, 1.0, 0.0],
        [1, 1, 1, 6, 0.5, 0, 0, 0, 1.0, 0.0],
        [0, 0, 1, 7, 1.2, 0, 0, 0, 1.0, 0.0]
    ], dtype=np.float32)

    detector = EnsembleAnomalyDetector()
    detector.fit(X_train)

    # Anomaly vector (organ changed, no procedure, no consent, cross hospital conflict)
    x_anomaly = np.array([1, 0, 0, 1, 2.5, 1, 1, 0, 0.7, 0.85], dtype=np.float32)
    res = detector.predict(x_anomaly)
    assert "anomaly_score" in res
    assert res["model"] == "Ensemble(IF+LOF+SVM)"

def test_transparent_risk_scoring_matrix():
    # Normal case
    risk_normal = TransparentRiskEngine.calculate_risk(
        has_organ_change=False,
        has_procedure=False,
        is_legitimate_surgery=False,
        has_evidence_gap=False,
        has_conflict=False,
        has_temporal_gap=False,
        ml_anomaly_score=0.05
    )
    assert risk_normal["risk_score"] == 0
    assert risk_normal["risk_category"] == "NORMAL"

    # High Risk Anomaly (e.g. PAT-1003)
    risk_anomaly = TransparentRiskEngine.calculate_risk(
        has_organ_change=True,
        has_procedure=False,
        is_legitimate_surgery=False,
        has_evidence_gap=True,
        has_conflict=False,
        has_temporal_gap=False,
        ml_anomaly_score=0.85
    )
    assert risk_anomaly["risk_score"] >= 75
    assert risk_anomaly["risk_category"] == "HIGH_RISK"
    assert len(risk_anomaly["contributing_factors"]) >= 3
