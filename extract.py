"""Module 1: text extraction (PDF / image / txt), cleaning and chunking."""
import io
import re

import fitz  # PyMuPDF
from PIL import Image


def _ocr_image(img: Image.Image) -> str:
    import pytesseract  # needs Tesseract installed on the system
    return pytesseract.image_to_string(img)


def extract_text(data: bytes, filename: str) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        doc = fitz.open(stream=data, filetype="pdf")
        pages = []
        for page in doc:
            text = page.get_text().strip()
            if len(text) < 30:  # likely a scanned page -> OCR
                pix = page.get_pixmap(dpi=200)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                text = _ocr_image(img)
            pages.append(text)
        return clean_text("\n".join(pages))
    if name.endswith((".png", ".jpg", ".jpeg")):
        return clean_text(_ocr_image(Image.open(io.BytesIO(data))))
    return clean_text(data.decode("utf-8", errors="ignore"))


def clean_text(text: str) -> str:
    text = text.replace("\x0c", " ")
    text = re.sub(r"-\n(\w)", r"\1", text)          # re-join hyphenated words
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, size: int = 180, overlap: int = 30):
    """Sentence-aware chunking by approximate word count."""
    sentences = re.split(r"(?<=[.!?;])\s+", text)
    chunks, cur, count = [], [], 0
    for s in sentences:
        w = len(s.split())
        if count + w > size and cur:
            chunks.append(" ".join(cur))
            tail = " ".join(" ".join(cur).split()[-overlap:])
            cur, count = [tail], len(tail.split())
        cur.append(s)
        count += w
    if cur:
        chunks.append(" ".join(cur))
    return chunks
