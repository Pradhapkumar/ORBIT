import numpy as np
from sklearn.ensemble import IsolationForest
from typing import Dict, Any, Optional

class IsolationForestDetector:
    """
    Unsupervised Isolation Forest anomaly detector trained on synthetic clinical feature distributions.
    """

    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=random_state
        )
        self.is_fitted = False

    def fit(self, X: np.ndarray):
        self.model.fit(X)
        self.is_fitted = True

    def predict(self, x_vec: np.ndarray) -> Dict[str, Any]:
        """
        Returns:
            is_anomaly: bool (-1 from model)
            anomaly_score: float (0.0 to 1.0, higher = more anomalous)
        """
        if x_vec.ndim == 1:
            x_vec = x_vec.reshape(1, -1)

        if not self.is_fitted:
            # Fallback baseline scoring if model not explicitly fitted
            raw_score = 0.85 if (x_vec[0][0] == 1.0 and x_vec[0][1] == 0.0) else 0.05
            return {
                "is_anomaly": raw_score > 0.5,
                "anomaly_score": raw_score,
                "model": "IsolationForest-v1 (Unfitted Fallback)"
            }

        pred = self.model.predict(x_vec)[0] # -1 anomaly, 1 normal
        raw_score = -self.model.score_samples(x_vec)[0] # higher means more anomalous
        norm_score = float(1.0 / (1.0 + np.exp(-5.0 * (raw_score - 0.5))))

        return {
            "is_anomaly": pred == -1,
            "anomaly_score": round(norm_score, 4),
            "model": "IsolationForest-v1"
        }
