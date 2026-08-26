# src/indexer/vector_index.py
from __future__ import annotations
import os, re, io, math
from typing import List, Dict, Any, Iterable, Tuple

# =========================
# Public API used elsewhere
# =========================

def upsert_chunks(repo_id: int, chunks: List[Dict[str, Any]]) -> int:
    """
    Stub/no-op: accept chunks from the symbol/indexer pipeline and pretend to store them.
    Return the number of chunks 'upserted' so callers (indexer) don't crash.
    Each chunk typically looks like:
      { "id": "...", "text": "...",
        "meta": {"path": "...", "start_line": int, "end_line": int } }
    """
    # If you later wire a real vector DB, do the actual upsert here.
    return int(len(chunks or []))

def delete_where(repo_id: int, where: Dict[str, Any] | None = None) -> int:
    """
    Stub/no-op: pretend we deleted existing chunks matching a filter.
    Return the number of deleted items (0 for now).
    """
    return 0

def query(repo_id: int, question: str, top_k: int = 12) -> List[Dict[str, Any]]:
    """
    Try vector DB (optional _vector_impl) else fall back to lexical search over the cloned repo.
    Returns hits shaped as:
      { "text": str,
        "meta": {"path": str, "start_line": int, "end_line": int},
        "score": float }
    """
    # 1) Optional: try your vector DB impl if available
    try:
        from ._vector_impl import _your_vectordb_query_impl  # optional module
        hits = _your_vectordb_query_impl(repo_id, question, top_k * 2) or []
        if hits:
            normed = []
            for h in hits:
                text = h.get("text") or h.get("content") or ""
                meta = h.get("meta") or h.get("metadata") or {}
                if "document" in h and isinstance(h["document"], dict):
                    text = text or h["document"].get("text") or ""
                    meta = meta or h["document"].get("meta") or h["document"].get("metadata") or {}
                normed.append({
                    "text": text,
                    "meta": {
                        "path": meta.get("path") or meta.get("file") or meta.get("uri") or "",
                        "start_line": meta.get("start_line"),
                        "end_line": meta.get("end_line"),
                    },
                    "score": float(h.get("score", 0.0)),
                })
            return normed[:top_k]
    except Exception:
        # No vector impl or failed — fall back
        pass

    # 2) Lexical fallback
    return _lexical_repo_search(repo_id, question, top_k)

# =========================
# Lexical fallback helpers
# =========================

_WORD = re.compile(r"[A-Za-z0-9_]+")

def _tokenize_q(question: str) -> List[str]:
    toks = [t.lower() for t in _WORD.findall(question)]
    seen, out = set(), []
    for t in toks:
        if t not in seen and len(t) >= 3:
            seen.add(t); out.append(t)
    if not out:
        out = ["format", "split", "wrap", "line", "string", "quote"]
    return out[:12]

def _repo_root(repo_id: int) -> str:
    here = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return os.path.join(here, "data", "repos", f"repo_{repo_id}")

def _iter_code_files(root: str) -> Iterable[str]:
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if fn.endswith(".py"):
                yield os.path.join(dirpath, fn)

def _read_file_lines(path: str) -> List[str]:
    try:
        with io.open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except Exception:
        return []

def _score_window(lines: List[str], q_terms: List[str]) -> float:
    text = "\n".join(lines).lower()
    score = 0.0
    for t in q_terms:
        c = text.count(t)
        if c:
            score += 1.0 + math.log(1.0 + c)
    return score

def _make_windows(lines: List[str], win: int = 40, stride: int = 25) -> Iterable[Tuple[int, int, List[str]]]:
    n = len(lines)
    if n == 0:
        return
    i = 0
    while i < n:
        start = i
        end = min(n, i + win)
        yield start, end, lines[start:end]
        if end == n:
            break
        i += stride

def _lexical_repo_search(repo_id: int, question: str, top_k: int) -> List[Dict[str, Any]]:
    root = _repo_root(repo_id)
    if not os.path.isdir(root):
        return []

    q_terms = _tokenize_q(question)
    candidates: List[Dict[str, Any]] = []

    for abs_path in _iter_code_files(root):
        rel_path = abs_path.replace("\\", "/")
        if "/tests/" in rel_path or "/docs/" in rel_path or "/examples/" in rel_path:
            continue

        lines = _read_file_lines(abs_path)
        whole = "\n".join(lines).lower()
        if not any(t in whole for t in q_terms):
            continue

        for start, end, chunk_lines in _make_windows(lines, win=40, stride=25):
            s = _score_window(chunk_lines, q_terms)
            if s <= 0:
                continue
            candidates.append({
                "text": "\n".join(chunk_lines),
                "meta": {
                    "path": os.path.relpath(abs_path, root).replace("\\", "/"),
                    "start_line": start + 1,
                    "end_line": end,
                },
                "score": float(s),
            })

    candidates.sort(key=lambda x: x["score"], reverse=True)

    seen = set()
    out: List[Dict[str, Any]] = []
    for h in candidates:
        k = (h["meta"]["path"], h["meta"]["start_line"])
        if k in seen:
            continue
        seen.add(k)
        out.append(h)
        if len(out) >= top_k:
            break
    return out
