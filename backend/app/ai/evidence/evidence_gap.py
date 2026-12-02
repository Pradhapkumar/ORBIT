from typing import List, Dict, Any, Optional

class EvidenceGapDetector:
    """
    Detects critical evidence gaps in clinical records.
    NOTE: An evidence gap represents an unexplained longitudinal anomaly, NOT proof of wrongdoing.
    """

    @staticmethod
    def evaluate_evidence_gap(
        organ: str,
        previous_status: str,
        current_status: str,
        correlation_result: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        if previous_status == "PRESENT" and current_status == "ABSENT":
            supporting_procs = correlation_result.get("supporting_procedures", [])
            matching_consents = correlation_result.get("matching_consents", [])

            missing_items = []
            if not supporting_procs:
                missing_items.append("Documented CPT surgical excision procedure code")
            if not matching_consents:
                missing_items.append("Signed patient surgical excision consent authorization")

            if missing_items:
                return {
                    "gap_type": "UNEXPLAINED_ORGAN_ABSENCE",
                    "affected_organ": organ,
                    "previous_status": previous_status,
                    "current_status": current_status,
                    "missing_evidence": missing_items,
                    "risk_level": "HIGH",
                    "description": f"Organ status changed from {previous_status} to {current_status} without verified supporting procedural ledger records or consent.",
                    "recommendation": "Initiate human regulatory review and request institutional surgical ledger validation."
                }

        return None
