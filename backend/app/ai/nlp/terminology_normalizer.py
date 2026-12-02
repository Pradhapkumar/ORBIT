import re
from typing import Dict, Any, Optional, Tuple

CANONICAL_ORGANS = {
    "RIGHT_KIDNEY": [
        "right kidney", "r kidney", "right renal", "r renal", "right renal structure",
        "right renal parenchyma", "rt kidney", "rt renal"
    ],
    "LEFT_KIDNEY": [
        "left kidney", "l kidney", "left renal", "l renal", "left renal structure",
        "left renal parenchyma", "lt kidney", "lt renal"
    ],
    "LIVER": [
        "liver", "hepatic", "hepatic parenchyma", "hepatic lobe", "hepatic structure"
    ],
    "HEART": [
        "heart", "cardiac", "myocardium", "cardiac silhouette", "cardiovascular"
    ],
    "RIGHT_LUNG": [
        "right lung", "r lung", "right pulmonary", "rt lung", "right hemithorax"
    ],
    "LEFT_LUNG": [
        "left lung", "l lung", "left pulmonary", "lt lung", "left hemithorax"
    ],
    "PANCREAS": [
        "pancreas", "pancreatic", "pancreatic parenchyma", "pancreatic head", "pancreatic tail"
    ]
}

CANONICAL_PROCEDURES = {
    "NEPHRECTOMY_RIGHT": [
        "right nephrectomy", "radical right nephrectomy", "right radical nephrectomy",
        "laparoscopic right nephrectomy", "nephrectomy right", "cpt 50220", "50220",
        "excision of right kidney", "resection of right kidney"
    ],
    "NEPHRECTOMY_LEFT": [
        "left nephrectomy", "radical left nephrectomy", "left radical nephrectomy",
        "laparoscopic left nephrectomy", "nephrectomy left", "cpt 50225", "50225",
        "excision of left kidney", "resection of left kidney"
    ],
    "HEPATIC_RESECTION": [
        "hepatectomy", "partial hepatectomy", "liver resection", "hepatic lobectomy"
    ],
    "RENAL_BIOPSY": [
        "renal biopsy", "kidney biopsy", "core needle biopsy of kidney", "ultrasound guided biopsy"
    ]
}

class TerminologyNormalizer:
    @staticmethod
    def normalize_organ(text: str) -> Tuple[Optional[str], str, float]:
        """
        Normalize raw text variant to canonical organ concept.
        Returns: (canonical_concept, method, confidence)
        """
        cleaned = text.lower().strip()
        cleaned = re.sub(r"[^\w\s]", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned)

        # 1. Exact / Substring matching against canonical dictionary
        for canonical, synonyms in CANONICAL_ORGANS.items():
            for syn in synonyms:
                if syn in cleaned:
                    return canonical, "RULE_DICTIONARY", 0.98

        # 2. Heuristic word composition (e.g. "right ... kidney")
        if ("right" in cleaned or "rt " in cleaned) and ("kidney" in cleaned or "renal" in cleaned):
            return "RIGHT_KIDNEY", "HEURISTIC_COMPOSITION", 0.92
        if ("left" in cleaned or "lt " in cleaned) and ("kidney" in cleaned or "renal" in cleaned):
            return "LEFT_KIDNEY", "HEURISTIC_COMPOSITION", 0.92
        if ("right" in cleaned or "rt " in cleaned) and ("lung" in cleaned or "pulmonary" in cleaned):
            return "RIGHT_LUNG", "HEURISTIC_COMPOSITION", 0.92
        if ("left" in cleaned or "lt " in cleaned) and ("lung" in cleaned or "pulmonary" in cleaned):
            return "LEFT_LUNG", "HEURISTIC_COMPOSITION", 0.92
        if "liver" in cleaned or "hepatic" in cleaned:
            return "LIVER", "HEURISTIC_COMPOSITION", 0.95
        if "heart" in cleaned or "cardiac" in cleaned:
            return "HEART", "HEURISTIC_COMPOSITION", 0.95
        if "pancreas" in cleaned or "pancreatic" in cleaned:
            return "PANCREAS", "HEURISTIC_COMPOSITION", 0.95

        return None, "UNRECOGNIZED", 0.0

    @staticmethod
    def normalize_procedure(text: str) -> Tuple[Optional[str], str, float]:
        cleaned = text.lower().strip()
        for canonical, synonyms in CANONICAL_PROCEDURES.items():
            for syn in synonyms:
                if syn in cleaned:
                    return canonical, "RULE_DICTIONARY", 0.99
        return None, "UNRECOGNIZED", 0.0
