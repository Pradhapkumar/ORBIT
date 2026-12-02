from datetime import datetime
from typing import List, Dict, Any, Optional

class TemporalAnalyzer:
    """
    Analyzes multi-year temporal intervals, delays between scans, and continuity gaps.
    """

    @staticmethod
    def calculate_event_intervals(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        intervals = []
        if len(events) < 2:
            return intervals

        sorted_events = sorted(events, key=lambda x: str(x.get("date", "")))

        for i in range(1, len(sorted_events)):
            e1 = sorted_events[i - 1]
            e2 = sorted_events[i]

            d1_str = str(e1.get("date", ""))[:10]
            d2_str = str(e2.get("date", ""))[:10]

            try:
                dt1 = datetime.strptime(d1_str, "%Y-%m-%d")
                dt2 = datetime.strptime(d2_str, "%Y-%m-%d")
                delta_days = (dt2 - dt1).days
            except Exception:
                delta_days = 0

            intervals.append({
                "from_event_id": e1.get("id"),
                "to_event_id": e2.get("id"),
                "from_date": d1_str,
                "to_date": d2_str,
                "days_elapsed": delta_days,
                "cross_hospital": e1.get("hospital_code") != e2.get("hospital_code"),
                "is_long_gap": delta_days > 730 # > 2 years gap
            })

        return intervals
