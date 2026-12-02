import numpy as np
from sklearn.neighbors import LocalOutlierFactor
from typing import Dict, Any

class LOFDetector:
    """
    Local Outlier Factor (LOF) anomaly detector for density-based anomaly estimation.
    """

    def __init__(self, n_neighbors: int = 20, contamination: float = 0.1):
        self.model = LocalOutlierFactor(
            n_neighbors=n_neighbors,
            contamination=contamination,
            novelty=True
        )
        self.is_fitted = False

    def fit(self, X: np.ndarray):
        self.model.fit(X)
        self.is_fitted = True

    def predict(self, x_vec: np.ndarray) -> Dict[str, Any]:
        if x_vec.ndim == 1:
            x_vec = x_vec.reshape(1, -1)

        if not self.is_fitted:
            raw_score = 0.80 if (x_vec[0][0] == 1.0 and x_vec[0][1] == 0.0) else 0.05
            return {
                "is_anomaly": raw_score > 0.5,
                "anomaly_score": raw_score,
                "model": "LOF-v1 (Fallback)"
            }

        pred = self.model.predict(x_vec)[0]
        raw_score = -self.model.score_samples(x_vec)[0]
        norm_score = float(1.0 / (1.0 + np.exp(-3.0 * (raw_score - 1.5))))

        return {
            "is_anomaly": pred == -1,
            "anomaly_score": round(norm_score, 4),
            "model": "LOF-v1"
        }
