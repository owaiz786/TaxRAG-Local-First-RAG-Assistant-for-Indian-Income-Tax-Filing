import json, sys, ollama
from common import LLM, read_pdf, redact
from retrieve import search
from tax_engine import compute

PERIOD = "AY2026-27"
FIELDS = ["gross_salary", "other_income", "hra_exempt", "professional_tax", "sec80c",
          "sec80ccd1b", "sec80d", "home_loan_interest", "tds"]

def chat(system, user, **kw):
    return ollama.chat(model=LLM, think=False,
                       options={"temperature": 0, "num_ctx": 8192},
                       messages=[{"role": "system", "content": system},
                                 {"role": "user", "content": user}], **kw)

def extract(path):
    """Form 16 -> numbers. Held in memory only, never indexed to disk."""
    text = redact(read_pdf(path))
    if len(text) > 16000:
        print("Warning: document truncated, check every value.")
    schema = {"type": "object", "required": FIELDS,
              "properties": {f: {"type": "number"} for f in FIELDS}}
    r = chat("Extract annual rupee amounts from this Form 16. Use 0 if absent. "
             "Never calculate or guess.", text[:16000], format=schema)
    return json.loads(r["message"]["content"])

def confirm(values):
    print("\nCheck each value against your Form 16 (Enter keeps it):")
    for f in FIELDS:
        new = input(f"  {f} [{values[f]:,.0f}]: ").replace(",", "").strip()
        if new:
            values[f] = float(new)
    return values

def answer(question, facts):
    hits = search(question, PERIOD)
    if not hits:
        return "Nothing indexed for " + PERIOD + ". Run ingest.py first."
    context = "\n\n".join(f"[{i+1}] {m['source']} s.{m['section'] or '?'}\n{d}"
                          for i, (d, m) in enumerate(hits))
    r = chat(f"You answer Indian income tax questions for {PERIOD}. Use only the "
             "sources. Cite them as [1], [2]. If they do not answer, say so. "
             "Do no arithmetic; quote the computed figures as given.",
             f"SOURCES:\n{context}\n\nCOMPUTED:\n{facts}\n\nQUESTION: {redact(question)}")
    used = "\n".join(f"[{i+1}] {m['source']} s.{m['section'] or '?'}"
                     for i, (_, m) in enumerate(hits))
    return r["message"]["content"] + "\n\nRetrieved:\n" + used

if __name__ == "__main__":
    facts = "none"
    if len(sys.argv) > 1:
        values = confirm(extract(sys.argv[1]))
        results = [compute(r, **values) for r in ("old", "new")]
        facts = json.dumps(results)
        for r in results:
            print(r)
    while q := input("\nQuestion (Enter to quit): ").strip():
        print(answer(q, facts))
