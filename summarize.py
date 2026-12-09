"""Module 2: plain-language summarisation (map-reduce over chunks)."""
from models import generate
from extract import chunk_text

SIMPLIFY = ("Rewrite the following legal text in very simple English that a "
            "school student can understand. Keep key facts, names, dates and amounts.\n\n{t}")
COMBINE = ("Summarize the following points in simple English as a short paragraph:\n\n{t}")


def simplify_summary(text: str, group_words: int = 250):
    chunks = chunk_text(text, size=group_words, overlap=0)
    partial = [generate(SIMPLIFY.format(t=c), 120) for c in chunks]
    if len(partial) == 1:
        return partial[0], partial
    final = generate(COMBINE.format(t=" ".join(partial)[:2500]), 180)
    return final, partial


def readability(text: str) -> float:
    import textstat
    return textstat.flesch_reading_ease(text)
