from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.db.session import SessionLocal
from src.retriever.hybrid import hybrid

router = APIRouter(prefix="/search", tags=["search"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.get("")
def search(repo_id: int, q: str, top_k: int = 10, db: Session = Depends(get_db)):
    return {"results": hybrid(db, repo_id, q, top_k)}
