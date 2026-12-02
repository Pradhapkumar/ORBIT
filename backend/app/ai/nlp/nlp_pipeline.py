from typing import Dict, Any, List
from backend.app.ai.nlp.clinical_text_parser import ClinicalTextParser
from backend.app.ai.nlp.terminology_normalizer import TerminologyNormalizer
from backend.app.ai.nlp.negation_detector import NegationDetector
from backend.app.core.logging import logger

class NLPPipeline:
    """
    Unified entrypoint for the Medical NLP Engine.
    Executes lazy model initialization with instantaneous deterministic fallback.
    """

    _spacy_nlp = None
    _sentence_model = None

    @classmethod
    def process_text(cls, text: str) -> Dict[str, Any]:
        """
        Processes raw clinical report or notes narrative.
        """
        if not text:
            return {
                "organ_findings": [],
                "procedures": [],
                "entities": [],
                "pipeline_version": "v2.0-nlp-hybrid"
            }

        parsed = ClinicalTextParser.parse_report_text(text)
        parsed["pipeline_version"] = "v2.0-nlp-hybrid"
        return parsed

    @classmethod
    def normalize_term(cls, term: str) -> Dict[str, Any]:
        organ, method, conf = TerminologyNormalizer.normalize_organ(term)
        return {
            "original_text": term,
            "normalized_concept": organ,
            "normalization_method": method,
            "confidence": conf
        }
