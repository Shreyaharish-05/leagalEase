"""Module 3: entity + clause extraction (spaCy NER + regex rules)."""
import re

PATTERNS = {
    "Dates": r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*,?\s+\d{4})\b",
    "Amounts": r"(?:₹|Rs\.?|INR)\s?[\d,]+(?:\.\d+)?(?:\s?(?:lakhs?|crores?))?",
    "Durations": r"\b\d+\s+(?:days?|weeks?|months?|years?)\b",
    "Percentages": r"\b\d+(?:\.\d+)?\s?%",
}
OBLIGATION = re.compile(r"\b(shall|must|is required to|agrees to|liable|penalty|terminate|terminated|forfeit|notice)\b", re.I)

_nlp = None


def _spacy():
    global _nlp
    if _nlp is None:
        import spacy
        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            from spacy.cli import download
            download("en_core_web_sm")
            _nlp = spacy.load("en_core_web_sm")
    return _nlp


def extract_entities(text: str) -> dict:
    result = {k: sorted(set(re.findall(p, text, flags=re.I))) for k, p in PATTERNS.items()}
    doc = _spacy()(text[:100000])
    result["Parties / People"] = sorted({e.text.strip() for e in doc.ents if e.label_ == "PERSON"})
    result["Organisations"] = sorted({e.text.strip() for e in doc.ents if e.label_ == "ORG"})
    result["Places"] = sorted({e.text.strip() for e in doc.ents if e.label_ in ("GPE", "LOC")})
    return {k: v for k, v in result.items() if v}


def key_clauses(text: str, limit: int = 12):
    sents = re.split(r"(?<=[.;])\s+", text)
    return [s.strip() for s in sents if OBLIGATION.search(s)][:limit]
