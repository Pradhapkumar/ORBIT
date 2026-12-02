import pytest
from backend.app.ai.evidence.evidence_correlator import EvidenceCorrelator
from backend.app.ai.evidence.evidence_gap import EvidenceGapDetector
from backend.app.ai.evidence.evidence_graph import EvidenceGraphBuilder

def test_evidence_correlation_and_gap_detection():
    transition = {
        "organ": "RIGHT_KIDNEY",
        "previous_status": "PRESENT",
        "current_status": "ABSENT",
        "current_date": "2026-08-22"
    }

    # 1. When procedure & consent exist -> No gap
    correl_explained = EvidenceCorrelator.correlate_transition_with_evidence(
        transition=transition,
        procedures=[{"id": "proc-1", "code": "50220", "description": "Radical Nephrectomy"}],
        reports=[{"id": "rep-1", "title": "CT Scan", "findings": "Right kidney absent post nephrectomy"}],
        consents=[{"id": "c-1", "purpose": "Surgical Nephrectomy Authorization", "status": "GRANTED"}]
    )
    assert correl_explained["is_explained"] is True
    gap_explained = EvidenceGapDetector.evaluate_evidence_gap("RIGHT_KIDNEY", "PRESENT", "ABSENT", correl_explained)
    assert gap_explained is None

    # 2. When procedure & consent MISSING -> Evidence Gap Detected
    correl_gap = EvidenceCorrelator.correlate_transition_with_evidence(
        transition=transition,
        procedures=[],
        reports=[{"id": "rep-2", "title": "Emergency CT", "findings": "Empty fossa, right kidney absent"}],
        consents=[]
    )
    assert correl_gap["is_explained"] is False
    gap_detected = EvidenceGapDetector.evaluate_evidence_gap("RIGHT_KIDNEY", "PRESENT", "ABSENT", correl_gap)
    assert gap_detected is not None
    assert gap_detected["gap_type"] == "UNEXPLAINED_ORGAN_ABSENCE"
    assert len(gap_detected["missing_evidence"]) >= 1

def test_evidence_graph_generation():
    patient = {"patient_id": "PAT-1003", "first_name": "David", "last_name": "Miller", "risk_status": "HIGH_RISK"}
    organ_events = [
        {"id": "org-1", "organ": "RIGHT_KIDNEY", "status": "PRESENT", "date": "2024-05-10", "hospital_code": "HOSP-001"},
        {"id": "org-2", "organ": "RIGHT_KIDNEY", "status": "ABSENT", "date": "2026-08-22", "hospital_code": "HOSP-003"}
    ]
    graph = EvidenceGraphBuilder.build_graph(patient, organ_events, [], [], [], anomaly={"id": "case-1"})
    assert graph["total_nodes"] >= 3
    assert graph["total_edges"] >= 2
    # Ensure missing procedure node is present
    missing_nodes = [n for n in graph["nodes"] if n["type"] == "missingNode"]
    assert len(missing_nodes) == 1
