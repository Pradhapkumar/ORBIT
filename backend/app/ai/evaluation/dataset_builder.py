import random
from typing import List, Dict, Any, Tuple
import numpy as np

class SyntheticBenchmarkDatasetBuilder:
    """
    Generates a deterministic 500-case synthetic clinical dataset (400 train, 100 test)
    specifically designed to benchmark longitudinal anomaly detection without leaking test labels.
    """

    @classmethod
    def generate_dataset(cls, total_samples: int = 500, random_seed: int = 42) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        random.seed(random_seed)
        np.random.seed(random_seed)

        data = []

        # 1. NORMAL Cases (50% = 250 cases)
        for i in range(250):
            data.append({
                "patient_id": f"BENCH-{i+1:04d}",
                "category": "NORMAL",
                "is_anomaly": False,
                "features": {
                    "organ_status_change": 0,
                    "procedure_present": 0,
                    "consent_present": 1,
                    "supporting_evidence_count": random.randint(3, 8),
                    "timeline_gap_days": random.randint(180, 700),
                    "conflicting_records_count": 0,
                    "cross_hospital_conflicts": 0,
                    "record_edit_count": 0,
                    "data_completeness": round(random.uniform(0.90, 1.0), 2),
                    "semantic_conflict_score": 0.0
                }
            })

        # 2. LEGITIMATE_CHANGE Cases (20% = 100 cases)
        for i in range(250, 350):
            data.append({
                "patient_id": f"BENCH-{i+1:04d}",
                "category": "LEGITIMATE_CHANGE",
                "is_anomaly": False,
                "features": {
                    "organ_status_change": 1,
                    "procedure_present": 1,
                    "consent_present": 1,
                    "supporting_evidence_count": random.randint(4, 9),
                    "timeline_gap_days": random.randint(90, 365),
                    "conflicting_records_count": 0,
                    "cross_hospital_conflicts": 0,
                    "record_edit_count": 0,
                    "data_completeness": round(random.uniform(0.95, 1.0), 2),
                    "semantic_conflict_score": 0.05
                }
            })

        # 3. UNEXPLAINED_CHANGE Cases (15% = 75 cases)
        for i in range(350, 425):
            data.append({
                "patient_id": f"BENCH-{i+1:04d}",
                "category": "UNEXPLAINED_CHANGE",
                "is_anomaly": True,
                "features": {
                    "organ_status_change": 1,
                    "procedure_present": 0,
                    "consent_present": 0,
                    "supporting_evidence_count": random.randint(1, 3),
                    "timeline_gap_days": random.randint(365, 1200),
                    "conflicting_records_count": 0,
                    "cross_hospital_conflicts": 1,
                    "record_edit_count": 0,
                    "data_completeness": round(random.uniform(0.70, 0.90), 2),
                    "semantic_conflict_score": 0.85
                }
            })

        # 4. CONFLICT Cases (9% = 45 cases)
        for i in range(425, 470):
            data.append({
                "patient_id": f"BENCH-{i+1:04d}",
                "category": "CONFLICT",
                "is_anomaly": True,
                "features": {
                    "organ_status_change": 1,
                    "procedure_present": 0,
                    "consent_present": 1,
                    "supporting_evidence_count": random.randint(2, 4),
                    "timeline_gap_days": random.randint(30, 180),
                    "conflicting_records_count": 1,
                    "cross_hospital_conflicts": 1,
                    "record_edit_count": 1,
                    "data_completeness": round(random.uniform(0.60, 0.85), 2),
                    "semantic_conflict_score": 0.90
                }
            })

        # 5. MISSING_RECORD Cases (6% = 30 cases)
        for i in range(470, 500):
            data.append({
                "patient_id": f"BENCH-{i+1:04d}",
                "category": "MISSING_RECORD",
                "is_anomaly": True,
                "features": {
                    "organ_status_change": 1,
                    "procedure_present": 0,
                    "consent_present": 0,
                    "supporting_evidence_count": 1,
                    "timeline_gap_days": random.randint(500, 1500),
                    "conflicting_records_count": 0,
                    "cross_hospital_conflicts": 1,
                    "record_edit_count": 0,
                    "data_completeness": round(random.uniform(0.50, 0.75), 2),
                    "semantic_conflict_score": 0.70
                }
            })

        # Shuffle deterministically
        random.shuffle(data)

        # 80/20 train/test split (400 train, 100 test)
        train_set = data[:400]
        test_set = data[400:]

        return train_set, test_set
