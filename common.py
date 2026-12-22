import re, ollama, chromadb, pymupdf4llm

LLM = "qwen3.5:4b"
EMBED = "bge-m3"
DB = chromadb.PersistentClient(path="db").get_or_create_collection(
    "tax_law", metadata={"hnsw:space": "cosine"})

# Section headings such as "80C." or "**115BAC.**" at the start of a line
HEADING = re.compile(r"(?m)^(?=[#*\s]*\d{1,3}[A-Z]{0,5}\.[*\s])")

def read_pdf(path):
    return pymupdf4llm.to_markdown(str(path))

def chunk(text, size=1800, overlap=200):
    """Split on section headings, then by length. Returns (section, text)."""
    out = []
    for block in HEADING.split(text):
        block = block.strip()
        if not block:
            continue
        m = re.match(r"[#*\s]*(\d{1,3}[A-Z]{0,5})\.[*\s]", block)
        sec = m.group(1) if m else ""
        for i in range(0, len(block), size - overlap):
            out.append((sec, block[i:i + size]))
    return out

def embed(texts):
    return ollama.embed(model=EMBED, input=texts)["embeddings"]

PII = [(r"\b[A-Z]{5}\d{4}[A-Z]\b", "[PAN]"),
       (r"\b[A-Z]{4}\d{5}[A-Z]\b", "[TAN]"),
       (r"\b\d{4}\s?\d{4}\s?\d{4}\b", "[AADHAAR]"),
       (r"\b\d{9,18}\b", "[ACCOUNT]"),
       (r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]")]

def redact(text):
    for pattern, tag in PII:
        text = re.sub(pattern, tag, text)
    return text
