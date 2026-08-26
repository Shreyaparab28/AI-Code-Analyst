# src/llm/answer_orchestrator.py
from typing import List, Dict, Any
import json
from src.llm.local_llm import chat

_SYS = """You are an AI code analyst. Be concise, accurate, and cite exact file:line ranges when possible.
If you are unsure, say so. Avoid hallucinating paths.
"""

# -------- helpers
def _mk_context(hits: List[Dict[str, Any]], max_chars: int = 6000) -> str:
    parts = []
    used = 0
    for h in hits:
        meta = h.get("meta") or {}
        path = (meta.get("path") or h.get("path") or "").replace("\\", "/")
        start = meta.get("start_line")
        end = meta.get("end_line")
        head = (h.get("text") or h.get("content") or "").strip()
        snippet = head[:800]
        block = f"[{path}:{start}-{end}]\n{snippet}"
        if used + len(block) > max_chars:
            break
        parts.append(block)
        used += len(block)
    return "\n\n".join(parts)

def _safe_parse_json(s: str) -> Dict[str, Any] | None:
    try:
        data = json.loads(s)
        if isinstance(data, dict):
            return data
    except Exception:
        pass
    # try to locate {...} block
    try:
        start = s.index("{")
        end = s.rindex("}") + 1
        return json.loads(s[start:end])
    except Exception:
        return None

# -------- public
def answer_question(question: str, hits: List[Dict[str, Any]]) -> str:
    context = _mk_context(hits)
    prompt = f"""Given the following repository slices, answer the question and cite exact file:line ranges.
If code paths are present, point to them. If unclear, say so briefly.

QUESTION:
{question}

CONTEXT:
{context}

RESPONSE STYLE:
- Start with a 1–2 sentence direct answer.
- Optionally add a 2–5 bullet explanation.
- End with a section:
Exact slices:
- <path>:<start>-<end>
- ...
"""
    out = chat(
        [{"role": "system", "content": _SYS}, {"role": "user", "content": prompt}]
    )
    # Ensure it ends with “Exact slices:” even if model forgot
    if "Exact slices:" not in out:
        out = out.strip() + "\n\nExact slices:\n"
        for h in hits[:6]:
            m = h.get("meta") or {}
            p = (m.get("path") or "").replace("\\", "/")
            out += f"- {p}:{m.get('start_line')}-{m.get('end_line')}\n"
    return out

def answer_structured(question: str, hits: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Returns:
      {
        "short_answer": str,
        "modules": [{"path": str, "start_line": int, "end_line": int, "why": str}, ...]
      }
    """
    context = _mk_context(hits)
    prompt = f"""You must return STRICT JSON with two fields: "short_answer" (string) and "modules" (array).
Each item in "modules" must have fields: path (string), start_line (int), end_line (int), why (string).
Do not include any other keys. Do not include markdown. Do not include trailing commas.

QUESTION:
{question}

CONTEXT:
{context}

OUTPUT JSON SCHEMA EXAMPLE:
{{
  "short_answer": "one line summary",
  "modules": [
    {{"path":"src/foo.py", "start_line": 10, "end_line": 40, "why": "what happens there"}}
  ]
}}
"""
    raw = chat(
        [{"role": "system", "content": _SYS}, {"role": "user", "content": prompt}],
        max_new_tokens=600,
    )
    data = _safe_parse_json(raw) or {
        "short_answer": "Synthesized from top context. (Model JSON parse failed, returning best-effort.)",
        "modules": [],
    }

    # if modules is empty, backfill top hits as ranges
    if not data.get("modules"):
        mods = []
        for h in hits[:6]:
            m = h.get("meta") or {}
            mods.append({
                "path": (m.get("path") or "").replace("\\", "/"),
                "start_line": int(m.get("start_line") or 1),
                "end_line": int(m.get("end_line") or (int(m.get("start_line") or 1) + 39)),
                "why": "Relevant to the question per retriever score."
            })
        data["modules"] = mods

    # compact short answer from modules if still vague
    if not data.get("short_answer"):
        data["short_answer"] = ", ".join(
            f"{m['path']}:{m['start_line']}-{m['end_line']}" for m in data["modules"][:4]
        )
    return data
