import json
import os
import sys
from typing import Dict, Any

# Ensure project root in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))

from backend.app.ai.evaluation.dataset_builder import SyntheticBenchmarkDatasetBuilder
from backend.app.ai.evaluation.metrics import EvaluationMetricsCalculator
from backend.app.ai.anomaly.feature_engineering import FeatureExtractor
from backend.app.ai.anomaly.isolation_forest import IsolationForestDetector
from backend.app.ai.anomaly.ensemble import EnsembleAnomalyDetector
from backend.app.ai.nlp.terminology_normalizer import TerminologyNormalizer
from backend.app.ai.nlp.negation_detector import NegationDetector

TERMINOLOGY_TEST_CASES = [
    ("right kidney absent", "RIGHT_KIDNEY", "ABSENT"),
    ("right renal structure absent", "RIGHT_KIDNEY", "ABSENT"),
    ("right renal structure not visualized", "RIGHT_KIDNEY", "UNCERTAIN"),
    ("right kidney not seen", "RIGHT_KIDNEY", "UNCERTAIN"),
    ("R kidney absent", "RIGHT_KIDNEY", "ABSENT"),
    ("non-visualization of right renal structure", "RIGHT_KIDNEY", "UNCERTAIN"),
    ("Right kidney is visualized and appears normal", "RIGHT_KIDNEY", "PRESENT"),
    ("Left kidney intact and normal", "LEFT_KIDNEY", "PRESENT"),
    ("No evidence of right renal abnormality", "RIGHT_KIDNEY", "PRESENT"),
    ("Status post right nephrectomy", "RIGHT_KIDNEY", "ABSENT"),
    ("Empty right renal fossa", "RIGHT_KIDNEY", "ABSENT"),
    ("Hepatic parenchyma normal", "LIVER", "PRESENT"),
    ("Left lung intact", "LEFT_LUNG", "PRESENT"),
    ("Heart normal in size", "HEART", "PRESENT")
]

def run_ai_benchmark() -> Dict[str, Any]:
    # 1. Generate Dataset
    train_set, test_set = SyntheticBenchmarkDatasetBuilder.generate_dataset(500, random_seed=42)

    # 2. Extract Features
    X_train = FeatureExtractor.batch_extract([s["features"] for s in train_set])
    X_test = FeatureExtractor.batch_extract([s["features"] for s in test_set])
    y_test = [s["is_anomaly"] for s in test_set]

    # 3. Train & Evaluate Isolation Forest
    if_model = IsolationForestDetector()
    if_model.fit(X_train)

    if_preds = []
    for x in X_test:
        pred = if_model.predict(x)
        if_preds.append(pred["is_anomaly"])

    if_metrics = EvaluationMetricsCalculator.calculate_metrics(y_test, if_preds)

    # 4. Train & Evaluate Ensemble
    ensemble_model = EnsembleAnomalyDetector()
    ensemble_model.fit(X_train)

    ensemble_preds = []
    for x in X_test:
        pred = ensemble_model.predict(x)
        ensemble_preds.append(pred["is_anomaly"])

    ensemble_metrics = EvaluationMetricsCalculator.calculate_metrics(y_test, ensemble_preds)

    # 5. Benchmark Terminology Normalization & Negation
    term_correct = 0
    neg_correct = 0
    term_results = []

    for phrase, expected_organ, expected_status in TERMINOLOGY_TEST_CASES:
        norm_organ, method, conf = TerminologyNormalizer.normalize_organ(phrase)
        neg_analysis = NegationDetector.analyze_status(phrase)

        organ_match = (norm_organ == expected_organ)
        status_match = (neg_analysis["status"] == expected_status)

        if organ_match:
            term_correct += 1
        if status_match:
            neg_correct += 1

        term_results.append({
            "phrase": phrase,
            "expected_organ": expected_organ,
            "normalized_organ": norm_organ,
            "expected_status": expected_status,
            "detected_status": neg_analysis["status"],
            "organ_match": organ_match,
            "status_match": status_match
        })

    term_accuracy = term_correct / len(TERMINOLOGY_TEST_CASES)
    neg_accuracy = neg_correct / len(TERMINOLOGY_TEST_CASES)

    results = {
        "dataset_summary": {
            "total_samples": 500,
            "train_samples": len(train_set),
            "test_samples": len(test_set),
            "categories": ["NORMAL", "LEGITIMATE_CHANGE", "UNEXPLAINED_CHANGE", "CONFLICT", "MISSING_RECORD"]
        },
        "isolation_forest_metrics": if_metrics,
        "ensemble_metrics": ensemble_metrics,
        "terminology_benchmark": {
            "total_test_phrases": len(TERMINOLOGY_TEST_CASES),
            "organ_normalization_accuracy": round(term_accuracy, 4),
            "negation_status_accuracy": round(neg_accuracy, 4),
            "detailed_results": term_results
        },
        "benchmark_timestamp": "2026-08-27T18:00:00Z",
        "benchmark_version": "v2.0-synthetic"
    }

    # Save to json
    out_path = os.path.join(os.path.dirname(__file__), "benchmark_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    return results

if __name__ == "__main__":
    res = run_ai_benchmark()
    print("Benchmark complete!")
    print(f"Ensemble F1-Score: {res['ensemble_metrics']['f1_score']}")
    print(f"Ensemble Precision: {res['ensemble_metrics']['precision']}")
    print(f"Ensemble Recall: {res['ensemble_metrics']['recall']}")
    print(f"Terminology Accuracy: {res['terminology_benchmark']['organ_normalization_accuracy']}")
