from typing import List, Dict, Any, Optional

class StateTransitionDetector:
    """
    Detects organ status transitions across longitudinal events.
    Captures: PRESENT -> PRESENT (Stable), PRESENT -> ABSENT (Discrepancy/Surgery),
    ABSENT -> PRESENT (Contradiction/Transplant), PRESENT -> ABNORMAL (Pathology).
    """

    @staticmethod
    def detect_organ_transitions(organ_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Input: list of organ status records sorted chronologically:
        [{"organ": "RIGHT_KIDNEY", "status": "PRESENT", "date": "2024-01-10", "event_id": "...", "hospital": "..."}]
        """
        transitions = []
        if len(organ_events) < 2:
            return transitions

        for i in range(1, len(organ_events)):
            prev = organ_events[i - 1]
            curr = organ_events[i]

            prev_status = prev.get("status")
            curr_status = curr.get("status")

            if prev_status != curr_status:
                transition_type = "ORGAN_STATUS_CHANGE"
                if prev_status == "PRESENT" and curr_status == "ABSENT":
                    category = "ABSENCE_TRANSITION"
                elif prev_status == "ABSENT" and curr_status == "PRESENT":
                    category = "PRESENCE_CONTRADICTION"
                elif curr_status == "ABNORMAL":
                    category = "PATHOLOGY_DETECTED"
                else:
                    category = "STATUS_MODIFIED"

                transitions.append({
                    "organ": curr.get("organ"),
                    "transition_type": transition_type,
                    "category": category,
                    "previous_status": prev_status,
                    "current_status": curr_status,
                    "previous_date": prev.get("date"),
                    "current_date": curr.get("date"),
                    "previous_hospital": prev.get("hospital_name") or prev.get("hospital_code"),
                    "current_hospital": curr.get("hospital_name") or curr.get("hospital_code"),
                    "previous_event_id": prev.get("id") or prev.get("reference_id"),
                    "current_event_id": curr.get("id") or curr.get("reference_id"),
                    "is_critical": (prev_status == "PRESENT" and curr_status == "ABSENT")
                })

        return transitions
