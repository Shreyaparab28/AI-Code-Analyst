from fastapi import APIRouter, HTTPException, Query
from pathlib import Path

router = APIRouter(prefix="/files", tags=["files"])
REPO_ROOT = Path(".")

@router.get("/slice")
def file_slice(
    path: str = Query(...),
    start: int = Query(..., ge=1),
    end: int = Query(..., ge=1),
):
    p = (REPO_ROOT / path).resolve()
    root = REPO_ROOT.resolve()
    if not p.exists() or not p.is_file():
        raise HTTPException(404, "File not found")
    # basic traversal guard
    if root not in [p, *p.parents]:
        raise HTTPException(400, "Invalid path")
    if end < start:
        raise HTTPException(400, "end must be >= start")

    try:
        lines = p.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        raise HTTPException(415, "File is not UTF-8 text")

    s, e = max(1, start), min(len(lines), end)
    body = [f"{i:5}: {lines[i-1]}" for i in range(s, e+1)]
    return {"path": path, "start": s, "end": e, "total_lines": len(lines), "lines": body}
