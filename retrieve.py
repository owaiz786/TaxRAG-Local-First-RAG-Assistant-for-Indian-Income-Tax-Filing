import re
from rank_bm25 import BM25Okapi
from common import DB, embed

def tok(s):
    return re.findall(r"[a-z0-9]+", s.lower())

def search(query, period, k=5):
    """Hybrid search (meaning + keywords), limited to one period."""
    data = DB.get(where={"period": period})
    ids = data["ids"]
    if not ids:
        return []
    dense = DB.query(query_embeddings=embed([query]), where={"period": period},
                     n_results=min(20, len(ids)))["ids"][0]
    scores = BM25Okapi([tok(d) for d in data["documents"]]).get_scores(tok(query))
    sparse = [ids[i] for i in sorted(range(len(ids)), key=lambda i: -scores[i])[:20]]
    fused = {}
    for ranking in (dense, sparse):          # reciprocal rank fusion
        for rank, cid in enumerate(ranking):
            fused[cid] = fused.get(cid, 0) + 1 / (60 + rank)
    pos = {c: i for i, c in enumerate(ids)}
    top = sorted(fused, key=fused.get, reverse=True)[:k]
    return [(data["documents"][pos[c]], data["metadatas"][pos[c]]) for c in top]
