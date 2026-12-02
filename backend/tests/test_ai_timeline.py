import pytest
from backend.app.ai.timeline.state_transition import StateTransitionDetector
from backend.app.ai.timeline.comparison_engine import ComparisonEngine
from backend.app.ai.timeline.temporal_analyzer import TemporalAnalyzer

def test_organ_state_transition_detection():
    organ_history = [
        {"organ": "RIGHT_KIDNEY", "status": "PRESENT", "date": "2024-01-10", "hospital_code": "HOSP-001"},
        {"organ": "RIGHT_KIDNEY", "status": "PRESENT", "date": "2025-06-20", "hospital_code": "HOSP-002"},
        {"organ": "RIGHT_KIDNEY", "status": "ABSENT", "date": "2026-08-22", "hospital_code": "HOSP-003"}
    ]
    transitions = StateTransitionDetector.detect_organ_transitions(organ_history)
    assert len(transitions) == 1
    assert transitions[0]["previous_status"] == "PRESENT"
    assert transitions[0]["current_status"] == "ABSENT"
    assert transitions[0]["is_critical"] is True

def test_comparison_engine_classification():
    # Scenario A: Unchanged
    comp_unchanged = ComparisonEngine.compare_organ_states(
        {"RIGHT_KIDNEY": "PRESENT"},
        {"RIGHT_KIDNEY": "PRESENT"},
        []
    )
    assert comp_unchanged[0]["classification"] == "UNCHANGED"

    # Scenario B: Legitimate procedure explained
    comp_legit = ComparisonEngine.compare_organ_states(
        {"RIGHT_KIDNEY": "PRESENT"},
        {"RIGHT_KIDNEY": "ABSENT"},
        ["NEPHRECTOMY_RIGHT CPT 50220"]
    )
    assert comp_legit[0]["classification"] == "EXPECTED_CHANGE"

    # Scenario C: Unexplained change
    comp_unexplained = ComparisonEngine.compare_organ_states(
        {"RIGHT_KIDNEY": "PRESENT"},
        {"RIGHT_KIDNEY": "ABSENT"},
        []
    )
    assert comp_unexplained[0]["classification"] == "UNEXPECTED_CHANGE"
