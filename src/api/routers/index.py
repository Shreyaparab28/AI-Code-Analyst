# src/api/routers/index.py
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from pathlib import Path
from datetime import datetime
from time import perf_counter
import logging

from src.db.session import SessionLocal
from src.db.models import Repository, File, Symbol
from src.ingestor.git_client import clone_or_pull, file_sha
from src.ingestor.file_filter import is_indexable, lang_from_ext
from src.parser.tree_sitter_driver import python_parser
from src.parser.python_extractor import extract_symbols
from src.indexer.symbol_index import index_file_text

log = logging.getLogger("aca")
router = APIRouter(prefix="/repos", tags=["index"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class CreateRepo(BaseModel):
    git_url: str
    branch: str = "main"
    name: str

@router.post("")
def create_repo(body: CreateRepo, db: Session = Depends(get_db)):
    repo = Repository(name=body.name, git_url=body.git_url.strip(), default_branch=body.branch.strip())
    db.add(repo); db.commit(); db.refresh(repo)
    return {"repo_id": repo.id}

@router.post("/{repo_id}/index")
def index_repo(
    repo_id: int,
    force: int = Query(0, description="Set to 1 to re-parse all files and bypass filters"),
    db: Session = Depends(get_db),
):
    t0 = perf_counter()
    repo = db.get(Repository, repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="repo not found")

    url = (repo.git_url or "").strip()
    if not (url.startswith("http://") or url.startswith("https://") or url.startswith("git@")):
        raise HTTPException(status_code=400, detail=f"Invalid git_url: {url}")

    log.info("Indexing repo %s (%s) ...", repo.name, url)
    local = clone_or_pull(url, repo_id, repo.default_branch)
    log.info("Clone/pull done in %.1fs", perf_counter() - t0)

    parser = python_parser()
    all_py = [p for p in Path(local).rglob("*.py") if p.is_file()]
    log.info("Discovered %d Python files under %s", len(all_py), local)

    filtered_out = 0
    indexed_files = 0

    # Optional throttle for first runs:
    # max_files = 200

    for p in all_py:
        rel_path = str(p.relative_to(local))
        if not force and not is_indexable(p):
            filtered_out += 1
            continue
        # if indexed_files >= max_files: break

        t_file = perf_counter()
        lang = lang_from_ext(p)
        text_b = p.read_bytes()
        sha = file_sha(text_b)
        text = text_b.decode("utf-8", "ignore")

        file_row = db.query(File).filter(File.repo_id == repo_id, File.path == rel_path).one_or_none()
        if not file_row:
            file_row = File(repo_id=repo_id, path=rel_path, lang=lang, sha=sha)
            db.add(file_row); db.commit(); db.refresh(file_row)
        else:
            if not force and file_row.sha == sha:
                # unchanged, skip heavy work
                continue

        # Parse + extract
        tree = parser.parse(text_b)
        root = tree.root_node

        # wipe & insert fresh symbols
        db.query(Symbol).filter(Symbol.file_id == file_row.id).delete()
        db.flush()
        for s in extract_symbols(text, root):
            db.add(Symbol(
                repo_id=repo_id, file_id=file_row.id, kind=s.kind, name=s.name,
                signature=s.signature, start_line=s.start_line, end_line=s.end_line,
                docstring=s.docstring, parents={"path": s.parents} if s.parents else None
            ))
        db.flush()

        # Chunk + embed + upsert
        log.info("Chunk + embed: %s", file_row.path)
        index_file_text(db, repo_id, file_row, text)

        file_row.sha = sha
        file_row.last_parsed_at = datetime.utcnow()
        db.commit()
        indexed_files += 1
        log.info("Indexed %s in %.1fs", file_row.path, perf_counter() - t_file)

    repo.last_indexed_at = datetime.utcnow()
    db.commit()
    log.info("Index finished: %d indexed, %d filtered, total %d in %.1fs",
             indexed_files, filtered_out, len(all_py), perf_counter() - t0)
    return {"status": "ok", "indexed_files": indexed_files, "filtered": filtered_out, "total_py": len(all_py)}
