# src/retriever/rerank.py
from typing import List, Dict, Any
import math

def _score_of(hit: Dict[str, Any]) -> float:
    s = hit.get("score")
    try:
        return float(s) if s is not None else 0.0
    except Exception:
        return 0.0

def rerank_hits(
    hits: List[Dict[str, Any]],
    question: str,
    extra_keywords: List[str] | None = None,
) -> List[Dict[str, Any]]:
    q = (question or "").lower()
    kws = [k.lower() for k in (extra_keywords or [])]

    out = []
    for h in hits:
        text = (h.get("text") or h.get("content") or "").lower()
        path = ((h.get("meta") or {}).get("path") or h.get("path") or "").lower()
        base = _score_of(h)

        boost = 0.0
        if q and q in text:
            boost += 0.7
        for k in kws:
            if k and (k in text or k in path):
                boost += 0.3

        h2 = dict(h)
        h2["score"] = base + boost
        out.append(h2)

    out.sort(key=lambda x: x.get("score", 0.0), reverse=True)
    return out
