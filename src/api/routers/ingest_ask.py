# src/api/routers/ingest_ask.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from src.api.routers.index import create_repo, index_repo  # reuse your existing logic

router = APIRouter()

class IngestBody(BaseModel):
    git_url: str
    name: Optional[str] = None
    branch: Optional[str] = None
    force: bool = True

@router.post("/ingest")
def ingest_repo(body: IngestBody):
    repo = create_repo(name=body.name or "ad-hoc", git_url=body.git_url, branch=body.branch)
    res = index_repo(repo_id=repo["repo_id"], force=body.force)
    return {"repo_id": repo["repo_id"], **res}

class AskBody(BaseModel):
    git_url: str
    branch: Optional[str] = None
    question: str
    top_k: int = 8
    only: Optional[List[str]] = None
    exclude: Optional[List[str]] = None

@router.post("/ask")
def ask_on_git(body: AskBody):
    # Create or reuse
    repo = create_repo(name="ad-hoc", git_url=body.git_url, branch=body.branch)
    index_repo(repo_id=repo["repo_id"], force=False)
    # Ask
    from src.api.routers.qa import qa
    qa_request = {
        "repo_id": repo["repo_id"],
        "question": body.question,
        "top_k": body.top_k,
        "only": body.only,
        "exclude": body.exclude,
    }
    return qa(qa_request)
