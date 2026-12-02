from typing import List, Dict, Any

class ComparisonEngine:
    """
    Compares baseline/historical clinical states against recent/current clinical states
    across multiple connected hospital systems.
    """

    @staticmethod
    def compare_organ_states(
        historical_states: Dict[str, str], # {"RIGHT_KIDNEY": "PRESENT", ...}
        current_states: Dict[str, str],    # {"RIGHT_KIDNEY": "ABSENT", ...}
        supporting_procedures: List[str]   # ["NEPHRECTOMY_RIGHT", ...]
    ) -> List[Dict[str, Any]]:
        comparisons = []

        all_organs = set(list(historical_states.keys()) + list(current_states.keys()))

        for organ in all_organs:
            hist = historical_states.get(organ, "UNKNOWN")
            curr = current_states.get(organ, "UNKNOWN")

            if hist == "UNKNOWN" and curr == "UNKNOWN":
                classification = "UNKNOWN"
                reason = "No historical or current records available."
            elif hist == curr:
                classification = "UNCHANGED"
                reason = f"Organ status remained {curr} across all examinations."
            elif hist == "PRESENT" and curr == "ABSENT":
                # Check for explanatory procedure
                if any("NEPHRECTOMY" in p or "50220" in p or "RESECTION" in p for p in supporting_procedures if organ in p or "KIDNEY" in organ):
                    classification = "EXPECTED_CHANGE"
                    reason = "Documented surgical resection correlates with organ absence."
                else:
                    classification = "UNEXPECTED_CHANGE"
                    reason = "Organ status changed from PRESENT to ABSENT without documented surgical excision."
            elif hist == "ABSENT" and curr == "PRESENT":
                classification = "CONFLICT"
                reason = "Organ recorded as ABSENT previously, but now recorded as PRESENT without transplant ledger entry."
            elif curr == "ABNORMAL":
                classification = "DETERIORATED"
                reason = "New anatomical abnormality or mass detected."
            else:
                classification = "STATUS_MODIFIED"
                reason = f"Transitioned from {hist} to {curr}."

            comparisons.append({
                "organ": organ,
                "historical_status": hist,
                "current_status": curr,
                "classification": classification,
                "reason": reason
            })

        return comparisons
