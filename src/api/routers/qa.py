# src/api/routers/qa.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import logging, fnmatch
from typing import Any, Dict, List

from src.db.session import SessionLocal
from src.indexer.vector_index import query as vec_query
from src.retriever.rerank import rerank_hits
from src.llm.answer_orchestrator import answer_question, answer_structured

log = logging.getLogger("aca")
router = APIRouter(prefix="/qa", tags=["qa"])

# ----------------------- DB session -----------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------- Accessors (schema-agnostic) -----------------------
def _meta(hit: Dict[str, Any]) -> Dict[str, Any]:
    if isinstance(hit.get("meta"), dict):
        return hit["meta"]
    if isinstance(hit.get("metadata"), dict):
        return hit["metadata"]
    doc = hit.get("document") or {}
    if isinstance(doc, dict):
        if isinstance(doc.get("meta"), dict):
            return doc["meta"]
        if isinstance(doc.get("metadata"), dict):
            return doc["metadata"]
    return {}

def _path(hit: Dict[str, Any]) -> str:
    m = _meta(hit)
    p = m.get("path") or m.get("file") or m.get("uri") or ""
    if not p and isinstance(hit.get("path"), str):
        p = hit["path"]
    return p

def _text(hit: Dict[str, Any]) -> str:
    if isinstance(hit.get("text"), str):
        return hit["text"]
    if isinstance(hit.get("content"), str):
        return hit["content"]
    doc = hit.get("document") or {}
    if isinstance(doc, dict) and isinstance(doc.get("text"), str):
        return doc["text"]
    return ""

def _norm_path(p: str) -> str:
    return (p or "").replace("\\", "/").lower()

# ----------------------- Filters --------------------------
def _match_any_glob(path: str, globs: List[str]) -> bool:
    p = _norm_path(path)
    return any(fnmatch.fnmatch(p, g.lower()) for g in globs)

def _keep_by_globs(hit: Dict[str, Any], only: List[str] | None, exclude: List[str] | None) -> bool:
    p = _path(hit)
    if exclude and _match_any_glob(p, exclude):
        return False
    if only:
        return _match_any_glob(p, only)
    return True

def _keep_by_keywords_any(hit: Dict[str, Any], kws: List[str]) -> bool:
    if not kws:
        return True
    p = _norm_path(_path(hit))
    t = _text(hit).lower()
    return any((k in p) or (k in t) for k in kws)

def _fallback_if_empty(candidate: List[Dict[str, Any]], original: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return candidate if candidate else original

# ----------------------- Models ---------------------------
class QARequest(BaseModel):
    repo_id: int
    question: str
    top_k: int = 12
    only: List[str] | None = None
    exclude: List[str] | None = None
    keywords_any: List[str] | None = None
    prefer_structured: bool = False  # if true, /qa returns short-answer + exact slices

class QAResponse(BaseModel):
    answer: str

class QADebugRequest(BaseModel):
    repo_id: int
    question: str
    top_k: int = 12
    only: List[str] | None = None
    exclude: List[str] | None = None
    keywords_any: List[str] | None = None

class QAStructuredRequest(BaseModel):
    repo_id: int
    question: str
    top_k: int = 12
    only: List[str] | None = None
    exclude: List[str] | None = None
    keywords_any: List[str] | None = None

class QAStructuredResponse(BaseModel):
    short_answer: str
    modules: List[Dict[str, Any]]

# ----------------------- Core filter/rank -----------------
def _filter_rank(body: QADebugRequest) -> List[Dict[str, Any]]:
    hits = vec_query(body.repo_id, body.question, top_k=max(50, body.top_k * 4))
    if not hits:
        return []

    default_excludes = ["tests/**", "docs/**", "examples/**"]
    exclude = body.exclude or default_excludes
    only = body.only or None

    filtered = [h for h in hits if _keep_by_globs(h, only, exclude)]
    filtered = _fallback_if_empty(filtered, hits)

    kws = [k.lower() for k in (body.keywords_any or [])]
    filtered_kw = [h for h in filtered if _keep_by_keywords_any(h, kws)] if kws else filtered
    filtered_kw = _fallback_if_empty(filtered_kw, filtered)

    ranked = rerank_hits(
        filtered_kw,
        body.question,
        extra_keywords=(["format_str", "linegen", "wrap", "split", "bracket"] if not kws else None),
    )
    return ranked

# ----------------------- Routes ---------------------------
@router.post("/raw")
def qa_raw(body: QADebugRequest, db: Session = Depends(get_db)):
    hits = vec_query(body.repo_id, body.question, top_k=max(50, body.top_k * 4))
    sample = []
    for h in hits[:8]:
        sample.append({
            "keys": list(h.keys()),
            "path": _path(h),
            "has_meta": bool(_meta(h)),
            "text_head": _text(h)[:120],
        })
    return {"raw_sample": sample, "count": len(hits)}

@router.post("", response_model=QAResponse)
def qa(body: QARequest, db: Session = Depends(get_db)):
    ranked = _filter_rank(body)
    if not ranked:
        return {"answer": "I couldn't find any relevant chunks yet. Try re-indexing, asking a more specific question, or verifying the repository ID."}

    hits_final = ranked[: body.top_k] or ranked[: body.top_k]
    if body.prefer_structured:
        st = answer_structured(body.question, hits_final)
        lines = [st.get("short_answer", "").strip() or "No short answer."]
        if st.get("modules"):
            lines.append("")
            lines.append("Exact slices:")
            for m in st["modules"]:
                lines.append(f"- {m['path']}:{m.get('start_line')}-{m.get('end_line')}")
        return {"answer": "\n".join(lines)}

    answer = answer_question(body.question, hits_final)
    return {"answer": answer}

@router.post("/debug")
def qa_debug(body: QADebugRequest, db: Session = Depends(get_db)):
    ranked = _filter_rank(body)
    take = ranked[: max(10, body.top_k)]
    out = []
    for h in take:
        m = _meta(h)
        out.append({
            "path": (_path(h) or "").replace("\\", "/"),
            "start_line": m.get("start_line"),
            "end_line": m.get("end_line"),
            "preview": _text(h).strip().splitlines()[:2],
            "score": h.get("score", None),
        })
    return {"results": out}

@router.post("/structured", response_model=QAStructuredResponse)
def qa_structured(body: QAStructuredRequest, db: Session = Depends(get_db)):
    ranked = _filter_rank(body)
    if not ranked:
        return {"short_answer": "No relevant chunks were found. Re-index and try again.", "modules": []}
    return answer_structured(body.question, ranked[: body.top_k])
