from typing import Dict, Any, List

class TransparentRiskEngine:
    """
    Transparent, explainable risk scoring engine calculating 0-100 prototype anomaly scores
    with itemized contributing factor breakdowns.
    """

    WEIGHTS = {
        "ORGAN_STATUS_CHANGE": 30,
        "MISSING_EXPECTED_PROCEDURE": 25,
        "EVIDENCE_GAP": 20,
        "CROSS_HOSPITAL_CONFLICT": 10,
        "TEMPORAL_INCONSISTENCY": 10,
        "ML_ANOMALY_SIGNAL": 5
    }

    @classmethod
    def calculate_risk(
        cls,
        has_organ_change: bool,
        has_procedure: bool,
        is_legitimate_surgery: bool,
        has_evidence_gap: bool,
        has_conflict: bool,
        has_temporal_gap: bool,
        ml_anomaly_score: float, # 0.0 to 1.0
        is_uncertain: bool = False
    ) -> Dict[str, Any]:
        contributing_factors = []
        raw_score = 0

        if is_legitimate_surgery:
            return {
                "risk_score": 15,
                "risk_category": "NORMAL",
                "contributing_factors": [
                    {
                        "factor": "VERIFIED_SURGICAL_CHANGE",
                        "weight": 15,
                        "description": "Documented radical surgical excision procedure and signed consent on ledger."
                    }
                ],
                "recommendation": "Normal expected post-operative change. No review required."
            }

        if is_uncertain:
            return {
                "risk_score": 30,
                "risk_category": "REVIEW_REQUIRED",
                "contributing_factors": [
                    {
                        "factor": "UNCERTAINTY_SIGNAL",
                        "weight": 30,
                        "description": "Non-visualization / sub-optimal scan quality requires follow-up verification."
                    }
                ],
                "recommendation": "Recommend elective follow-up ultrasound scan for definitive anatomical visualization."
            }

        if has_organ_change:
            raw_score += cls.WEIGHTS["ORGAN_STATUS_CHANGE"]
            contributing_factors.append({
                "factor": "ORGAN_STATUS_CHANGE",
                "weight": cls.WEIGHTS["ORGAN_STATUS_CHANGE"],
                "description": "Longitudinal organ state changed from verified PRESENT to ABSENT."
            })

        if not has_procedure and has_organ_change:
            raw_score += cls.WEIGHTS["MISSING_EXPECTED_PROCEDURE"]
            contributing_factors.append({
                "factor": "MISSING_EXPECTED_PROCEDURE",
                "weight": cls.WEIGHTS["MISSING_EXPECTED_PROCEDURE"],
                "description": "No corresponding CPT surgical excision procedure code documented across connected hospitals."
            })

        if has_evidence_gap:
            raw_score += cls.WEIGHTS["EVIDENCE_GAP"]
            contributing_factors.append({
                "factor": "EVIDENCE_GAP",
                "weight": cls.WEIGHTS["EVIDENCE_GAP"],
                "description": "Missing explanatory surgical consent and post-operative clinical notes."
            })

        if has_conflict:
            raw_score += cls.WEIGHTS["CROSS_HOSPITAL_CONFLICT"]
            contributing_factors.append({
                "factor": "CROSS_HOSPITAL_CONFLICT",
                "weight": cls.WEIGHTS["CROSS_HOSPITAL_CONFLICT"],
                "description": "Contradictory organ status reports between independent hospital nodes."
            })

        if has_temporal_gap:
            raw_score += cls.WEIGHTS["TEMPORAL_INCONSISTENCY"]
            contributing_factors.append({
                "factor": "TEMPORAL_INCONSISTENCY",
                "weight": cls.WEIGHTS["TEMPORAL_INCONSISTENCY"],
                "description": "Significant multi-year observation gap preceding unexplained state change."
            })

        if ml_anomaly_score > 0.6:
            ml_weight = int(cls.WEIGHTS["ML_ANOMALY_SIGNAL"] * ml_anomaly_score)
            raw_score += ml_weight
            contributing_factors.append({
                "factor": "ML_ANOMALY_SIGNAL",
                "weight": ml_weight,
                "description": f"Isolation Forest detected multi-variate statistical anomaly pattern (Score: {ml_anomaly_score:.2f})."
            })

        total_score = min(99, max(0, raw_score))

        if total_score >= 60:
            category = "HIGH_RISK"
            recommendation = "Flagged for immediate authorized human regulatory review and clinical audit."
        elif total_score >= 25:
            category = "REVIEW_REQUIRED"
            recommendation = "Routine medical record review advised to resolve data continuity gaps."
        else:
            category = "NORMAL"
            recommendation = "Consistent longitudinal clinical record. No action required."

        return {
            "risk_score": total_score,
            "risk_category": category,
            "contributing_factors": contributing_factors,
            "recommendation": recommendation
        }
