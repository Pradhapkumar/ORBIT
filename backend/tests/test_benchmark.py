import pytest
from backend.app.ai.evaluation.benchmark import run_ai_benchmark

def test_ai_benchmark_execution():
    results = run_ai_benchmark()
    assert "isolation_forest_metrics" in results
    assert "ensemble_metrics" in results
    assert "terminology_benchmark" in results
    assert results["dataset_summary"]["total_samples"] == 500
    assert results["dataset_summary"]["test_samples"] == 100
    assert results["ensemble_metrics"]["accuracy"] > 0.60
    assert results["terminology_benchmark"]["organ_normalization_accuracy"] > 0.85
