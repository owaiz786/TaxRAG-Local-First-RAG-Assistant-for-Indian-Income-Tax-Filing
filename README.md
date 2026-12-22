# TaxRAG: Local-First RAG Assistant for Indian Income Tax (AY 2026-27)

Ask questions about Indian tax documents, get answers with sources, and compare the old and new tax regimes from a Form 16. Everything runs on your own machine with **Qwen 3.5 4B** through Ollama, so no tax data is sent to a cloud LLM API.

![Python](https://img.shields.io/badge/Python-3.11%2B-blue) ![LLM](https://img.shields.io/badge/LLM-Qwen%203.5%204B-purple) ![Runs](https://img.shields.io/badge/inference-100%25%20local-green)

## The problem

Tax filing needs three things that a plain chatbot handles badly: **current rules** (they change by year), **private documents** (PAN, salary) and **exact arithmetic**. TaxRAG handles each one separately.

| Challenge | Design decision |
|---|---|
| Rules differ by year | Every chunk is tagged with its period, and search is filtered to it |
| Exact terms (`80CCD(1B)`) and plain-English questions | Hybrid search: BM25 + dense embeddings, merged with Reciprocal Rank Fusion |
| LLMs make arithmetic mistakes | Tax is computed by a deterministic Python engine, never by the model |
| Sensitive personal data | Local inference, regex masking of identifiers, Form 16 never written to the index |
| Extraction errors | Structured JSON output, then the user confirms every figure |

## Architecture

```mermaid
flowchart LR
    A[Official tax PDFs] --> B[PyMuPDF4LLM to Markdown]
    B --> C[Section-aware chunking]
    C --> D[bge-m3 embeddings]
    D --> E[(ChromaDB)]
    Q[Question] --> H[Hybrid retrieval: dense + BM25 + RRF]
    E --> H
    H --> L[Qwen 3.5 4B]
    F[Form 16] --> R[PII masking] --> X[JSON extraction] --> V[User confirms] --> T[Tax engine]
    T --> L
    L --> O[Answer with citations]
```

## Features

- **Grounded Q&A** with numbered citations and a list of retrieved chunks
- **Old vs new regime comparison**: slabs, standard deduction, Section 87A rebate, marginal relief and 4% cess
- **Form 16 extraction** constrained by a JSON schema
- **PII masking** for PAN, TAN, Aadhaar, account numbers and email addresses

## Tech stack

Python · Ollama · Qwen 3.5 4B · bge-m3 · ChromaDB · rank-bm25 · PyMuPDF4LLM

## Quick start

Install [Ollama](https://ollama.com/download), then:

```bash
git clone https://github.com/owaiz786/taxrag.git
cd taxrag
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen3.5:4b
ollama pull bge-m3
```

Put official PDFs (for example ITR instructions and CBDT circulars) in `data/public/AY2026-27/`, then:

```bash
python ingest.py              # build the index
python app.py                 # ask questions
python app.py form16.pdf      # compare regimes, then ask questions
```

## Project structure

| File | Responsibility |
|---|---|
| `ingest.py` | Parse, chunk, embed and index public documents |
| `retrieve.py` | Period-filtered hybrid search with rank fusion |
| `tax_engine.py` | Deterministic tax calculation |
| `app.py` | Extraction, confirmation and Q&A loop |
| `common.py` | Models, vector store, chunking and PII masking |

## Known limitations

- The calculator covers resident individuals below 60 with salary and normal-rate income up to ₹50 lakh. No capital gains or surcharge.
- Text-based PDFs only; no OCR.
- PII masking is pattern-based and does not catch names or addresses.
- Section-aware chunking suits Acts better than ITR forms.
- A 4B model can misread sources, so verify answers against the cited document.

## Roadmap

- [ ] Retrieval evaluation set with recall@5
- [ ] Automated tests for the tax engine
- [ ] AIS / Form 26AS mismatch detection
- [ ] Support for the Income-tax Act, 2025 (Tax Year 2026-27)
- [ ] Web interface

## Disclaimer

An educational project, not tax advice. Check results with the official portal or a Chartered Accountant.