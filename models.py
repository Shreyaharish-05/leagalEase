"""Shared model loader (cached) for the generator model."""
from functools import lru_cache

GEN_MODEL = "google/flan-t5-base"
EMB_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def generator():
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    return (
        AutoTokenizer.from_pretrained(GEN_MODEL),
        AutoModelForSeq2SeqLM.from_pretrained(GEN_MODEL),
    )


@lru_cache(maxsize=1)
def embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMB_MODEL)


def generate(prompt: str, max_new_tokens: int = 160) -> str:
    import torch

    tokenizer, model = generator()
    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )
    with torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            num_beams=4,
            no_repeat_ngram_size=3,
        )
    return tokenizer.decode(output_ids[0], skip_special_tokens=True).strip()
