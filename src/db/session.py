# src/db/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from src.config import get_settings

settings = get_settings()

class Base(DeclarativeBase):
    pass

db_url = settings.DATABASE_URL or "sqlite:///./aca.db"
try:
    make_url(db_url)
except ArgumentError:
    db_url = "sqlite:///./aca.db"  # safe fallback

engine = create_engine(db_url, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

def init_db():
    from .models import Repository, File, Symbol, Chunk, Reference
    Base.metadata.create_all(engine)
