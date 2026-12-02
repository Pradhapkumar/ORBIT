import pytest
from backend.app.ai.nlp.terminology_normalizer import TerminologyNormalizer
from backend.app.ai.nlp.negation_detector import NegationDetector
from backend.app.ai.nlp.entity_extractor import EntityExtractor
from backend.app.ai.nlp.clinical_text_parser import ClinicalTextParser

def test_terminology_normalization_variations():
    cases = [
        ("right kidney absent", "RIGHT_KIDNEY"),
        ("right renal structure absent", "RIGHT_KIDNEY"),
        ("R kidney absent", "RIGHT_KIDNEY"),
        ("rt renal structure", "RIGHT_KIDNEY"),
        ("left kidney intact", "LEFT_KIDNEY"),
        ("hepatic lobe", "LIVER"),
        ("pancreatic head", "PANCREAS")
    ]
    for text, expected in cases:
        organ, method, conf = TerminologyNormalizer.normalize_organ(text)
        assert organ == expected
        assert conf > 0.8

def test_negation_and_uncertainty_distinctions():
    # 1. Definitive present
    p1 = NegationDetector.analyze_status("Right kidney is visualized and appears normal.")
    assert p1["status"] == "PRESENT"
    assert p1["finding_type"] == "VISUALIZED"

    # 2. Definitive absent
    p2 = NegationDetector.analyze_status("Right kidney is completely absent with empty renal fossa.")
    assert p2["status"] == "ABSENT"
    assert p2["finding_type"] == "ABSENT"

    # 3. Not visualized / uncertain (NOT automatically absent!)
    p3 = NegationDetector.analyze_status("Non-visualization of the right renal structure due to bowel gas.")
    assert p3["status"] == "UNCERTAIN"
    assert p3["finding_type"] == "NOT_VISUALIZED"

    # 4. Ruled out pathology
    p4 = NegationDetector.analyze_status("No evidence of right kidney abnormality or mass.")
    assert p4["status"] == "PRESENT"
    assert p4["finding_type"] == "NO_ABNORMALITY"

def test_full_clinical_text_parser():
    sample_text = (
        "Abdominal CT with IV Contrast on March 14, 2024. "
        "Bilateral renal structures examined. The left kidney is present and intact. "
        "The right kidney is absent with surgical ligation clips in place. "
        "Patient underwent laparoscopic right nephrectomy previously."
    )
    parsed = ClinicalTextParser.parse_report_text(sample_text)
    assert len(parsed["organ_findings"]) >= 2
    organs = [f["organ"] for f in parsed["organ_findings"]]
    assert "LEFT_KIDNEY" in organs
    assert "RIGHT_KIDNEY" in organs
    assert len(parsed["dates"]) >= 1
