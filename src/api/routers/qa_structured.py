# src/api/routers/qa_structured.py
from __future__ import annotations
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import fnmatch

from src.db.session import SessionLocal
from src.indexer.vector_index import query as vec_query
from src.retriever.rerank import rerank_hits, balance_by_file

router = APIRouter(prefix="/qa", tags=["qa-structured"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def _norm(p: str) -> str:
    return (p or "").replace("\\", "/").lower()

def _match_any_glob(path: str, globs):
    p = _norm(path or "")
    return any(fnmatch.fnmatch(p, g.lower()) for g in (globs or []))

def _keep(hit, only, exclude):
    p = (hit.get("meta") or {}).get("path") or ""
    if exclude and _match_any_glob(p, exclude):
        return False
    if only:
        return _match_any_glob(p, only)
    return True

def _reason_for(path: str) -> str:
    p = _norm(path)
    if "linegen.py" in p: return "line breaking and wrapping generator"
    if "format_str.py" in p: return "top-level formatting orchestration"
    if "bracket" in p: return "bracket/parenthesis split & layout rules"
    if "string" in p: return "string normalization/quoting decisions"
    if "transform" in p: return "AST transforms that affect line layout"
    return "relevant formatting logic"

class QAStructuredRequest(BaseModel):
    repo_id: int
    question: str
    top_k: int = 8
    only: list[str] | None = None
    exclude: list[str] | None = ["tests/**","docs/**","examples/**"]

class QAStructuredResponse(BaseModel):
    files: list[dict]
    note: str | None = None

@router.post("/structured", response_model=QAStructuredResponse)
def qa_structured(body: QAStructuredRequest, db: Session = Depends(get_db)):
    hits = vec_query(body.repo_id, body.question, top_k=max(50, body.top_k * 5))
    hits = [h for h in hits if _keep(h, body.only, body.exclude)]
    hits = rerank_hits(hits, body.question,
                       extra_keywords=["format_str","linegen","wrap","split","bracket","transform"])
    hits = balance_by_file(hits, max_per_file=2)[:body.top_k]

    out = []
    for h in hits:
        m = h.get("meta") or {}
        path = (m.get("path") or "").replace("\\", "/")
        out.append({
            "path": path,
            "start": m.get("start_line"),
            "end": m.get("end_line"),
            "reason": _reason_for(path),
        })
    return {"files": out, "note": "Heuristic JSON (no LLM)."}
