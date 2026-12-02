import re
from datetime import datetime
from typing import Optional, Dict, Any, List

class TemporalExtractor:
    """
    Extracts explicit calendar dates and relative clinical temporal anchors from clinical text.
    """

    DATE_PATTERNS = [
        # YYYY-MM-DD
        (r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", "%Y-%m-%d"),
        # MM/DD/YYYY
        (r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", "%m/%d/%Y"),
        # Month DD, YYYY
        (r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})\b", "%B %d %Y"),
        # Mon DD YYYY (e.g. Jan 10, 2024)
        (r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})\b", "%b %d %Y")
    ]

    RELATIVE_PATTERNS = {
        "POST_OPERATIVE": [r"\bpost-op(?:erative)?\b", r"\bfollow-up scan\b", r"\bsubsequent\b"],
        "PRE_OPERATIVE": [r"\bpre-op(?:erative)?\b", r"\bbaseline scan\b", r"\binitial exam\b"],
        "EMERGENCY": [r"\bemergency intake\b", r"\bacutely\b", r"\bon presentation\b"]
    }

    @classmethod
    def extract_dates(cls, text: str) -> List[Dict[str, Any]]:
        results = []
        for pattern, fmt in cls.DATE_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                raw_str = match.group(0).replace(",", "").strip()
                try:
                    # Clean up month strings
                    parts = raw_str.split()
                    if len(parts) == 3 and not parts[0].isdigit():
                        dt = datetime.strptime(f"{parts[0][:3]} {parts[1]} {parts[2]}", "%b %d %Y")
                    else:
                        dt = datetime.strptime(raw_str, fmt)
                    iso_str = dt.strftime("%Y-%m-%d")
                    results.append({
                        "raw_text": match.group(0),
                        "iso_date": iso_str,
                        "start_char": match.start(),
                        "end_char": match.end()
                    })
                except Exception:
                    continue
        return results

    @classmethod
    def extract_relative_anchor(cls, text: str) -> Optional[str]:
        text_lower = text.lower()
        for anchor, patterns in cls.RELATIVE_PATTERNS.items():
            if any(re.search(p, text_lower) for p in patterns):
                return anchor
        return None
