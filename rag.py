"""Module 4: retrieval-augmented question answering."""
import numpy as np

from extract import chunk_text
from models import embedder, generate

QA_PROMPT = ("Answer the question using only the context. If the answer is not in the "
             "context, say 'Not mentioned in the document'.\n\nContext: {c}\n\nQuestion: {q}\nAnswer:")


class DocQA:
    def __init__(self, text: str):
        self.chunks = chunk_text(text, size=120, overlap=25)
        vecs = embedder().encode(self.chunks, normalize_embeddings=True)
        self.vectors = np.asarray(vecs, dtype="float32")

    def retrieve(self, question: str, k: int = 3):
        q = embedder().encode([question], normalize_embeddings=True)
        scores = self.vectors @ np.asarray(q[0], dtype="float32")
        ids = np.argsort(scores)[::-1][:min(k, len(self.chunks))]
        return [(self.chunks[i], float(scores[i])) for i in ids]

    def answer(self, question: str, k: int = 3):
        hits = self.retrieve(question, k)
        context = " ".join(c for c, _ in hits)
        return generate(QA_PROMPT.format(c=context[:2200], q=question), 80), hits
