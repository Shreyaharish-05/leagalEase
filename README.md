# Legal & Government Document Simplifier (NLP Micro Project)

Pipeline: Upload -> Extraction/OCR -> Chunking -> [Summarizer | NER+rules | FAISS retriever] -> Q&A -> Streamlit UI

## Setup
    pip install -r requirements.txt
    # OCR (only for scanned PDFs/images): install Tesseract (Windows installer / `sudo apt install tesseract-ocr`)
    python -m spacy download en_core_web_sm

## Run
    streamlit run app.py
    python evaluate.py eval_sample.json     # ROUGE, readability, QA F1

## Models
- Generator: google/flan-t5-base (summary simplification + QA); swap to flan-t5-large in models.py for quality
- Embeddings: all-MiniLM-L6-v2, index: FAISS (cosine)
- NER: spaCy en_core_web_sm + regex for dates, amounts, durations, percentages
