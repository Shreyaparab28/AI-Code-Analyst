# src/retriever/hybrid.py
from __future__ import annotations
from typing import List, Dict
from difflib import SequenceMatcher
from sqlalchemy.orm import Session

from src.db.models import Symbol
from src.indexer.vector_index import query as vector_query


def fuzzy_symbol_search(db: Session, repo_id: int, q: str, k: int = 8) -> List[Dict]:
    """
    Fuzzy-match symbols by name in Python (no DB-specific FTS needed).
    Returns: [{"symbol_id", "name", "file_id", "score"}]
    """
    # Fetch minimal columns; returns a list of row-tuples: (id, name, file_id)
    rows = db.query(Symbol.id, Symbol.name, Symbol.file_id).filter(Symbol.repo_id == repo_id).all()

    ql = (q or "").lower().strip()
    if not ql:
        return []

    scored = []
    for sid, name, file_id in rows:
        if not name:
            continue
        nl = name.lower()

        # Base similarity
        score = SequenceMatcher(None, nl, ql).ratio()

        # Small boosts for prefix/substring matches
        if nl.startswith(ql):
            score += 0.2
        if ql in nl:
            score += 0.1

        scored.append((sid, name, file_id, min(score, 1.0)))

    scored.sort(key=lambda t: t[3], reverse=True)
    top = scored[:k]

    return [
        {"symbol_id": sid, "name": name, "file_id": file_id, "score": score}
        for sid, name, file_id, score in top
    ]


def hybrid(db: Session, repo_id: int, q: str, top_k: int = 8) -> List[Dict]:
    """
    Current MVP: return vector hits (best context for the LLM).
    Symbol hits are computed (for future UI/ranking) but not merged into contexts yet.
    If you want to blend, you can re-rank or inject symbol-derived snippets here.
    """
    # Compute (but don't fail if symbol search has edge cases)
    try:
        _ = fuzzy_symbol_search(db, repo_id, q, k=top_k)
    except Exception:
        _ = []

    # Use dense retrieval results for the QA orchestrator (expected shape: [{"text":..., "meta":{...}}])
    vec_hits = vector_query(repo_id, q, top_k=top_k)
    return vec_hits
