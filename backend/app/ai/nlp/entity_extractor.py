import re
from typing import List, Dict, Any
from backend.app.ai.nlp.terminology_normalizer import TerminologyNormalizer

# Known clinical dictionaries
DIAGNOSES_TERMS = [
    "renal cell carcinoma", "malignant neoplasm", "low back pain", "hypertension",
    "diabetes mellitus", "type 2 diabetes", "hematuria", "flank pain", "hydronephrosis",
    "kidney stones", "nephrolithiasis", "asthma", "hypothyroidism", "chronic kidney disease"
]

MEDICATIONS_TERMS = [
    "ibuprofen", "paracetamol", "acetaminophen", "lisinopril", "metformin",
    "amoxicillin", "atorvastatin", "aspirin", "omeprazole", "losartan"
]

LAB_TERMS = [
    "serum creatinine", "creatinine", "estimated gfr", "egfr", "blood urea nitrogen",
    "bun", "hemoglobin", "white blood cell count", "platelets"
]

MODALITY_TERMS = [
    "ct with iv contrast", "contrast ct", "ct scan", "computed tomography",
    "renal ultrasound", "ultrasound", "sonogram", "mri", "magnetic resonance", "x-ray", "radiograph"
]

class EntityExtractor:
    """
    Extracts structured clinical named entities from raw clinical narratives.
    """

    @classmethod
    def extract_entities(cls, text: str) -> List[Dict[str, Any]]:
        entities = []
        text_lower = text.lower()

        # 1. Extract Organs
        for canonical, synonyms in [
            ("RIGHT_KIDNEY", ["right kidney", "r kidney", "right renal", "r renal", "rt kidney"]),
            ("LEFT_KIDNEY", ["left kidney", "l kidney", "left renal", "l renal", "lt kidney"]),
            ("LIVER", ["liver", "hepatic"]),
            ("HEART", ["heart", "cardiac"]),
            ("RIGHT_LUNG", ["right lung", "r lung"]),
            ("LEFT_LUNG", ["left lung", "l lung"]),
            ("PANCREAS", ["pancreas", "pancreatic"])
        ]:
            for syn in synonyms:
                pattern = r"\b" + re.escape(syn) + r"\b"
                for match in re.finditer(pattern, text_lower):
                    entities.append({
                        "entity_type": "ORGAN",
                        "text": match.group(0),
                        "canonical_id": canonical,
                        "start": match.start(),
                        "end": match.end(),
                        "confidence": 0.98
                    })

        # 2. Extract Procedures
        for term in ["radical nephrectomy", "nephrectomy", "renal biopsy", "hepatectomy", "cpt 50220"]:
            pattern = r"\b" + re.escape(term) + r"\b"
            for match in re.finditer(pattern, text_lower):
                norm_proc, _, conf = TerminologyNormalizer.normalize_procedure(match.group(0))
                entities.append({
                    "entity_type": "PROCEDURE",
                    "text": match.group(0),
                    "canonical_id": norm_proc or term.upper(),
                    "start": match.start(),
                    "end": match.end(),
                    "confidence": conf or 0.95
                })

        # 3. Extract Diagnoses
        for diag in DIAGNOSES_TERMS:
            pattern = r"\b" + re.escape(diag) + r"\b"
            for match in re.finditer(pattern, text_lower):
                entities.append({
                    "entity_type": "DIAGNOSIS",
                    "text": match.group(0),
                    "canonical_id": diag.upper().replace(" ", "_"),
                    "start": match.start(),
                    "end": match.end(),
                    "confidence": 0.92
                })

        # 4. Extract Medications
        for med in MEDICATIONS_TERMS:
            pattern = r"\b" + re.escape(med) + r"\b"
            for match in re.finditer(pattern, text_lower):
                entities.append({
                    "entity_type": "MEDICATION",
                    "text": match.group(0),
                    "canonical_id": med.upper(),
                    "start": match.start(),
                    "end": match.end(),
                    "confidence": 0.95
                })

        # 5. Extract Modalities
        for mod in MODALITY_TERMS:
            pattern = r"\b" + re.escape(mod) + r"\b"
            for match in re.finditer(pattern, text_lower):
                entities.append({
                    "entity_type": "IMAGING_MODALITY",
                    "text": match.group(0),
                    "canonical_id": mod.upper().replace(" ", "_"),
                    "start": match.start(),
                    "end": match.end(),
                    "confidence": 0.96
                })

        return entities
