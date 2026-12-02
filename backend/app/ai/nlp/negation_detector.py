import re
from typing import Dict, Any, Tuple

class NegationDetector:
    """
    Advanced clinical status and negation detector.
    Distinguishes definitive presence, definitive absence, non-visualization/uncertainty,
    negated pathology ("no evidence of mass"), and historical contexts.
    """

    # Definitive absence markers
    DEFINITIVE_ABSENCE_PATTERNS = [
        r"\b(?:absent|surgically absent|completely absent|status post nephrectomy|s/p nephrectomy|resected|removed|excised)\b",
        r"\bempty (?:renal )?fossa\b",
        r"\b(?:is|was) not present\b",
        r"\babsence of (?:the )?(?:right |left |r |l )?(?:kidney|renal|lung|lobe)\b"
    ]

    # Non-visualization / Uncertainty (distinct from proven anatomical absence)
    NOT_VISUALIZED_PATTERNS = [
        r"\b(?:not visualized|non-visualization|not seen|unvisualized|poorly visualized|suboptimally visualized|obscured by bowel gas)\b",
        r"\bunable to (?:visualize|delineate|identify)\b",
        r"\bquestionable (?:presence|absence)\b",
        r"\bpossible\b",
        r"\bsuspected\b"
    ]

    # Negation of Pathology (e.g. "no evidence of mass" -> organ is present, abnormality ruled out)
    RULED_OUT_ABNORMALITY_PATTERNS = [
        r"\bno evidence of (?:(?:[\w\s]+?)\s+)?(?:mass|calculi|hydronephrosis|abnormality|tumor|lesion|obstruction)\b",
        r"\bwithout (?:(?:[\w\s]+?)\s+)?(?:focal lesion|abnormality|mass|hydronephrosis)\b",
        r"\bnegative for (?:(?:[\w\s]+?)\s+)?(?:mass|calculi|hydronephrosis)\b",
        r"\bnormal (?:in size|appearance|parenchyma|contours)\b"
    ]

    # Historical context patterns
    HISTORICAL_PATTERNS = [
        r"\b(?:history of|h/o|prior|previous|remote|status post in \d{4})\b"
    ]

    # Definitive presence patterns
    DEFINITIVE_PRESENCE_PATTERNS = [
        r"\b(?:present|visualized|intact|demonstrated|identified|intact and well-perfused|normal bilateral|preserved)\b",
        r"\b(?:both|bilateral) (?:kidneys|lungs|renal structures) (?:are )?present\b"
    ]

    @classmethod
    def analyze_status(cls, context_text: str) -> Dict[str, Any]:
        """
        Analyzes a sentence or clinical phrase containing an organ reference.
        Returns:
            status: "PRESENT" | "ABSENT" | "UNCERTAIN" | "ABNORMAL" | "UNKNOWN"
            finding_type: "VISUALIZED" | "ABSENT" | "NOT_VISUALIZED" | "NO_ABNORMALITY" | "HISTORICAL"
            certainty: "HIGH" | "MEDIUM" | "LOW"
            is_historical: bool
            raw_matched_pattern: str
        """
        text = context_text.lower().strip()
        is_historical = any(re.search(p, text) for p in cls.HISTORICAL_PATTERNS)

        # 1. Check for Negation of Pathology ("No evidence of kidney abnormality")
        for p in cls.RULED_OUT_ABNORMALITY_PATTERNS:
            if re.search(p, text):
                return {
                    "status": "PRESENT",
                    "finding_type": "NO_ABNORMALITY",
                    "certainty": "HIGH",
                    "is_historical": is_historical,
                    "explanation": "Report explicitly states no pathology or abnormality; organ structure is present and normal."
                }

        # 2. Check for Definitive Absence ("Right kidney is absent / surgically resected")
        for p in cls.DEFINITIVE_ABSENCE_PATTERNS:
            if re.search(p, text):
                return {
                    "status": "ABSENT",
                    "finding_type": "ABSENT",
                    "certainty": "HIGH",
                    "is_historical": is_historical,
                    "explanation": "Explicit clinical finding of anatomical or surgical absence."
                }

        # 3. Check for Not Visualized / Uncertainty ("Non-visualization of right kidney")
        for p in cls.NOT_VISUALIZED_PATTERNS:
            if re.search(p, text):
                return {
                    "status": "UNCERTAIN",
                    "finding_type": "NOT_VISUALIZED",
                    "certainty": "MEDIUM",
                    "is_historical": is_historical,
                    "explanation": "Organ not visualized or sub-optimally seen; does not definitively prove anatomical absence."
                }

        # 4. Check for Definitive Presence ("Right kidney is visualized and normal")
        for p in cls.DEFINITIVE_PRESENCE_PATTERNS:
            if re.search(p, text):
                return {
                    "status": "PRESENT",
                    "finding_type": "VISUALIZED",
                    "certainty": "HIGH",
                    "is_historical": is_historical,
                    "explanation": "Direct imaging or surgical visualization confirming organ presence."
                }

        # 5. Check for Abnormal tissue/lesion
        if any(w in text for w in ["mass", "carcinoma", "neoplasm", "lesion", "cystic", "abnormal"]):
            return {
                "status": "ABNORMAL",
                "finding_type": "ABNORMAL_FINDING",
                "certainty": "HIGH",
                "is_historical": is_historical,
                "explanation": "Organ is present with documented anatomical abnormality or mass."
            }

        return {
            "status": "UNKNOWN",
            "finding_type": "UNCERTAIN",
            "certainty": "LOW",
            "is_historical": is_historical,
            "explanation": "Insufficient status or polarity indicators in context window."
        }
