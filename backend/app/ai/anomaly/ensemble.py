import numpy as np
from typing import Dict, Any
from backend.app.ai.anomaly.isolation_forest import IsolationForestDetector
from backend.app.ai.anomaly.lof import LOFDetector
from backend.app.ai.anomaly.one_class_svm import OneClassSVMDetector

class EnsembleAnomalyDetector:
    """
    Ensemble model combining Isolation Forest, Local Outlier Factor, and One-Class SVM.
    """

    def __init__(self):
        self.if_detector = IsolationForestDetector()
        self.lof_detector = LOFDetector()
        self.svm_detector = OneClassSVMDetector()

    def fit(self, X: np.ndarray):
        self.if_detector.fit(X)
        self.lof_detector.fit(X)
        self.svm_detector.fit(X)

    def predict(self, x_vec: np.ndarray) -> Dict[str, Any]:
        if_res = self.if_detector.predict(x_vec)
        lof_res = self.lof_detector.predict(x_vec)
        svm_res = self.svm_detector.predict(x_vec)

        # Weighted combination: 50% IF, 30% LOF, 20% SVM
        composite_score = (
            0.50 * if_res["anomaly_score"] +
            0.30 * lof_res["anomaly_score"] +
            0.20 * svm_res["anomaly_score"]
        )

        is_anomaly = composite_score > 0.50 or if_res["is_anomaly"]

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(composite_score, 4),
            "isolation_forest_score": if_res["anomaly_score"],
            "lof_score": lof_res["anomaly_score"],
            "svm_score": svm_res["anomaly_score"],
            "model": "Ensemble(IF+LOF+SVM)"
        }
