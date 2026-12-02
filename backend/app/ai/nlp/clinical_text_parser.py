import re
from typing import List, Dict, Any, Optional
from backend.app.ai.nlp.entity_extractor import EntityExtractor
from backend.app.ai.nlp.terminology_normalizer import TerminologyNormalizer
from backend.app.ai.nlp.negation_detector import NegationDetector
from backend.app.ai.nlp.temporal_extractor import TemporalExtractor

class ClinicalTextParser:
    """
    Parses unstructured diagnostic imaging reports, procedure notes, and encounter narratives
    into structured organ findings, procedures, and temporal events.
    """

    @classmethod
    def parse_report_text(cls, narrative_text: str) -> Dict[str, Any]:
        sentences = [s.strip() for s in re.split(r"[.\n;]+", narrative_text) if len(s.strip()) > 3]
        
        extracted_organ_findings: List[Dict[str, Any]] = []
        extracted_procedures: List[Dict[str, Any]] = []
        extracted_dates = TemporalExtractor.extract_dates(narrative_text)
        relative_anchor = TemporalExtractor.extract_relative_anchor(narrative_text)

        for s in sentences:
            # Check for organ references in sentence
            s_lower = s.lower()
            for canonical_organ in ["RIGHT_KIDNEY", "LEFT_KIDNEY", "LIVER", "HEART", "RIGHT_LUNG", "LEFT_LUNG", "PANCREAS"]:
                norm_organ, method, conf = TerminologyNormalizer.normalize_organ(s)
                if norm_organ == canonical_organ or (canonical_organ.replace("_", " ").lower() in s_lower):
                    status_analysis = NegationDetector.analyze_status(s)
                    extracted_organ_findings.append({
                        "organ": canonical_organ,
                        "status": status_analysis["status"],
                        "finding_type": status_analysis["finding_type"],
                        "certainty": status_analysis["certainty"],
                        "is_historical": status_analysis["is_historical"],
                        "explanation": status_analysis["explanation"],
                        "source_sentence": s,
                        "confidence": conf
                    })

            # Check for procedure mentions
            norm_proc, p_method, p_conf = TerminologyNormalizer.normalize_procedure(s)
            if norm_proc:
                extracted_procedures.append({
                    "procedure": norm_proc,
                    "source_sentence": s,
                    "confidence": p_conf
                })

        # Global entities
        all_entities = EntityExtractor.extract_entities(narrative_text)

        return {
            "organ_findings": extracted_organ_findings,
            "procedures": extracted_procedures,
            "dates": extracted_dates,
            "relative_anchor": relative_anchor,
            "entities": all_entities,
            "sentences_count": len(sentences)
        }
