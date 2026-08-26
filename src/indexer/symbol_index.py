# src/indexer/symbol_index.py
from typing import List, Dict
from src.indexer.vector_index import upsert_chunks
from src.db.models import File
from pathlib import Path

# Tune these if needed
_CHUNK_MAX_LINES = 80
_CHUNK_OVERLAP = 20

def _line_chunks(text: str):
    lines = text.splitlines()
    n = len(lines)
    i = 0
    while i < n:
        j = min(n, i + _CHUNK_MAX_LINES)
        yield (i + 1, j, "\n".join(lines[i:j]))
        if j == n:
            break
        i = max(i + _CHUNK_MAX_LINES - _CHUNK_OVERLAP, j)  # step with overlap

def index_file_text(db_session, repo_id: int, file_row: File, text: str):
    records = []
    file_path_posix = Path(file_row.path).as_posix()  # NEW: normalize once

    for start_line, end_line, chunk_text in _line_chunks(text):
        rec_id = f"{file_row.id}:{start_line}-{end_line}"
        records.append({
            "id": rec_id,
            "text": chunk_text,
            "meta": {
                "path": file_path_posix,   # <-- use normalized path here
                "file_id": file_row.id,
                "repo_id": repo_id,
                "start_line": start_line,
                "end_line": end_line,
            }
        })

    if records:
        upsert_chunks(repo_id, records)
