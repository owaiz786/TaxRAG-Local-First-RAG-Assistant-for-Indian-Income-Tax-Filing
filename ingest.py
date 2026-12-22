"""Index public tax documents: data/public/<period>/*.pdf, e.g. data/public/AY2026-27/"""
from pathlib import Path
from common import DB, read_pdf, chunk, embed

for pdf in Path("data/public").glob("*/*.pdf"):
    period = pdf.parent.name
    parts = chunk(read_pdf(pdf))
    DB.delete(where={"$and": [{"source": pdf.name}, {"period": period}]})
    for i in range(0, len(parts), 16):
        batch = parts[i:i + 16]
        docs = [t for _, t in batch]
        DB.add(ids=[f"{period}/{pdf.name}/{i+j}" for j in range(len(batch))],
               documents=docs, embeddings=embed(docs),
               metadatas=[{"source": pdf.name, "period": period, "section": s}
                          for s, _ in batch])
    print(f"{period}/{pdf.name}: {len(parts)} chunks")
