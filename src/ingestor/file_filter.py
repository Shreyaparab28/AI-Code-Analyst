from pathlib import Path

IGNORES = {"node_modules",".git",".pytest_cache","__pycache__","dist","build",".venv",".mypy_cache"}
TEXT_EXTS = {".py"}  # start with python

def is_indexable(path: Path) -> bool:
    parts = set(path.parts)
    if parts & IGNORES: return False
    if path.suffix.lower() in TEXT_EXTS and path.stat().st_size < 2_000_000:
        return True
    return False

def lang_from_ext(path: Path) -> str:
    return "python" if path.suffix.lower()==".py" else "text"
