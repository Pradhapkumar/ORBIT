from typing import List, Dict, Any
from backend.app.ai.timeline.state_transition import StateTransitionDetector
from backend.app.ai.timeline.temporal_analyzer import TemporalAnalyzer

class LongitudinalTimelineBuilder:
    """
    Assembles a unified longitudinal timeline, analyzes state transitions,
    and structures multi-hospital chronology.
    """

    @staticmethod
    def build_timeline_summary(events: List[Dict[str, Any]], organ_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        sorted_events = sorted(events, key=lambda x: str(x.get("date", "")))
        sorted_organs = sorted(organ_records, key=lambda x: str(x.get("event_date") or x.get("date", "")))

        # Group organ records by organ name
        organs_by_name: Dict[str, List[Dict[str, Any]]] = {}
        for r in sorted_organs:
            org = r.get("organ", "UNKNOWN")
            if org not in organs_by_name:
                organs_by_name[org] = []
            organs_by_name[org].append(r)

        all_transitions = []
        for org_name, org_list in organs_by_name.items():
            trans = StateTransitionDetector.detect_organ_transitions(org_list)
            all_transitions.extend(trans)

        intervals = TemporalAnalyzer.calculate_event_intervals(sorted_events)

        return {
            "total_events": len(sorted_events),
            "date_range": {
                "start": sorted_events[0].get("date") if sorted_events else None,
                "end": sorted_events[-1].get("date") if sorted_events else None
            },
            "transitions": all_transitions,
            "intervals": intervals
        }
