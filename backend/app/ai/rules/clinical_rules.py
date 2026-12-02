from typing import List, Dict, Any, Tuple

class ClinicalRuleEngine:
    """
    Deterministic Clinical & Legal Compliance Rule Engine for Organ Traceability.
    Enforces medical logic constraints before passing signals to ML or hybrid scorers.
    """

    RULES = [
        {
            "id": "RULE_1_ABSENCE_PROCEDURE_LOOKUP",
            "name": "Organ Absence Procedure Requirement",
            "description": "If an organ transitions from PRESENT to ABSENT, a corresponding surgical procedure code must be verified.",
            "severity": "CRITICAL"
        },
        {
            "id": "RULE_2_LEGITIMATE_SURGICAL_CHANGE",
            "name": "Verified Surgical Excision",
            "description": "If organ is ABSENT with documented CPT surgical procedure and signed consent, classify as VERIFIED_MEDICAL_CHANGE.",
            "severity": "INFO"
        },
        {
            "id": "RULE_3_UNEXPLAINED_ABSENCE_FLAG",
            "name": "Unexplained Organ Absence",
            "description": "If organ changes to ABSENT without procedural documentation, trigger HIGH_RISK_ANOMALY alert.",
            "severity": "HIGH_RISK"
        },
        {
            "id": "RULE_4_UNCERTAINTY_SAFETY",
            "name": "Non-Visualization Safety Principle",
            "description": "Statements indicating 'not visualized' or 'suboptimally seen' must NOT be classified as anatomical absence.",
            "severity": "WARNING"
        },
        {
            "id": "RULE_5_CROSS_HOSPITAL_CONTRADICTION",
            "name": "Cross-Hospital State Contradiction",
            "description": "If two concurrent hospital reports declare opposite organ statuses without elapsed surgical event, mark CONFLICT.",
            "severity": "HIGH_RISK"
        }
    ]

    @classmethod
    def evaluate_rules(
        cls,
        organ: str,
        previous_status: str,
        current_status: str,
        has_procedure: bool,
        has_consent: bool,
        has_report: bool,
        is_uncertain: bool = False
    ) -> Dict[str, Any]:
        triggered_rules = []
        classification = "NORMAL"
        risk_contribution = 0
        reasons = []

        # Rule 4: Non-visualization safety
        if is_uncertain:
            triggered_rules.append("RULE_4_UNCERTAINTY_SAFETY")
            reasons.append("Finding represents non-visualization rather than confirmed anatomical absence.")
            return {
                "classification": "REVIEW_REQUIRED",
                "risk_contribution": 25,
                "reasons": reasons,
                "triggered_rules": triggered_rules
            }

        # Rule 1 & 2 & 3: Absence evaluations
        if previous_status == "PRESENT" and current_status == "ABSENT":
            triggered_rules.append("RULE_1_ABSENCE_PROCEDURE_LOOKUP")
            
            if has_procedure and has_consent and has_report:
                triggered_rules.append("RULE_2_LEGITIMATE_SURGICAL_CHANGE")
                classification = "VERIFIED_MEDICAL_CHANGE"
                risk_contribution = 10
                reasons.append("Documented radical surgical excision with signed surgical consent.")
            else:
                triggered_rules.append("RULE_3_UNEXPLAINED_ABSENCE_FLAG")
                classification = "HIGH_RISK_ANOMALY"
                risk_contribution = 85
                reasons.append(f"Organ {organ} transitioned from PRESENT to ABSENT without verified surgical procedure code or consent.")

        elif previous_status == "ABSENT" and current_status == "PRESENT":
            triggered_rules.append("RULE_5_CROSS_HOSPITAL_CONTRADICTION")
            classification = "HIGH_RISK_ANOMALY"
            risk_contribution = 90
            reasons.append(f"Contradictory state: Organ {organ} recorded as ABSENT previously, but now recorded as PRESENT.")

        elif previous_status == current_status:
            classification = "NORMAL"
            risk_contribution = 0
            reasons.append(f"Organ {organ} state remains stable and consistent.")

        return {
            "classification": classification,
            "risk_contribution": risk_contribution,
            "reasons": reasons,
            "triggered_rules": triggered_rules
        }
