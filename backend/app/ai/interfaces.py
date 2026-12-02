from typing import Protocol, List, Dict, Any, Optional
import uuid

class AIService(Protocol):
    """Abstract interface for high-level clinical decision support AI services."""
    def analyze_patient_history(self, patient_id: uuid.UUID) -> Dict[str, Any]:
        ...

class MedicalNLPService(Protocol):
    """Abstract interface for spaCy/Clinical-BERT medical named entity extraction."""
    def extract_entities(self, clinical_text: str) -> List[Dict[str, Any]]:
        ...
        
    def normalize_term(self, query_term: str, target_ontology: str) -> float:
        ...

class TimelineAnalysisService(Protocol):
    """Abstract interface for longitudinal timeline discrepancy analysis."""
    def detect_timeline_gaps(self, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        ...

class AnomalyDetectionService(Protocol):
    """Abstract interface for unsupervised/supervised organ anomaly detection (Isolation Forest / Autoencoders)."""
    def evaluate_organ_anomaly(self, organ: str, previous_state: str, current_state: str, supporting_procedures: List[str]) -> Dict[str, Any]:
        ...

class RiskScoringService(Protocol):
    """Abstract interface for explainable risk scoring matrices."""
    def compute_risk_score(self, discrepancy_type: str, evidence_flags: Dict[str, bool]) -> int:
        ...

# --- PHASE 1 IMPLEMENTATION STUBS ---

class Phase1AnomalyDetectionStub:
    """
    Phase 1 Rule-Based Stub adhering to the AnomalyDetectionService interface.
    Ready for Phase 2 Isolation Forest replacement.
    """
    @staticmethod
    def evaluate_organ_anomaly(
        organ: str,
        previous_state: str,
        current_state: str,
        has_procedure: bool,
        has_report: bool,
        has_consent: bool
    ) -> Dict[str, Any]:
        if previous_state == current_state:
            return {
                "risk_score": 0,
                "risk_category": "NORMAL",
                "reasons": ["Organ state remains stable."]
            }
        
        if previous_state == "PRESENT" and current_state == "ABSENT":
            if has_procedure and has_report and has_consent:
                return {
                    "risk_score": 15,
                    "risk_category": "NORMAL",
                    "reasons": ["Documented surgical organ excision with verified consent and procedural reports."]
                }
            
            reasons = ["Organ status changed from PRESENT to ABSENT without verified surgical procedural record."]
            score = 60
            if not has_procedure:
                score += 20
                reasons.append("Missing CPT surgical procedure code on medical ledger.")
            if not has_report:
                score += 10
                reasons.append("Missing post-operative imaging justification.")
            if not has_consent:
                score += 4
                reasons.append("No active surgical consent documented on ledger.")
                
            return {
                "risk_score": min(99, score),
                "risk_category": "HIGH_RISK",
                "reasons": reasons
            }

        return {
            "risk_score": 30,
            "risk_category": "REVIEW_REQUIRED",
            "reasons": [f"Organ status transitioned from {previous_state} to {current_state}."]
        }
