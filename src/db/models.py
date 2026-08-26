from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text, ForeignKey, DateTime, JSON
from datetime import datetime
from .session import Base

class Repository(Base):
    __tablename__ = "repositories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    git_url: Mapped[str] = mapped_column(String(1024))
    default_branch: Mapped[str] = mapped_column(String(128), default="main")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_indexed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    language_stats: Mapped[dict | None] = mapped_column(JSON, default=None)

    files: Mapped[list["File"]] = relationship(back_populates="repo", cascade="all,delete")
    symbols: Mapped[list["Symbol"]] = relationship(back_populates="repo", cascade="all,delete")
    chunks: Mapped[list["Chunk"]] = relationship(back_populates="repo", cascade="all,delete")

class File(Base):
    __tablename__ = "files"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    repo_id: Mapped[int] = mapped_column(ForeignKey("repositories.id", ondelete="CASCADE"))
    path: Mapped[str] = mapped_column(String(1024))
    lang: Mapped[str] = mapped_column(String(64))
    sha: Mapped[str] = mapped_column(String(80))
    nloc: Mapped[int] = mapped_column(Integer, default=0)
    last_parsed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    repo: Mapped[Repository] = relationship(back_populates="files")
    symbols: Mapped[list["Symbol"]] = relationship(back_populates="file", cascade="all,delete")
    chunks: Mapped[list["Chunk"]] = relationship(back_populates="file", cascade="all,delete")

class Symbol(Base):
    __tablename__ = "symbols"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    repo_id: Mapped[int] = mapped_column(ForeignKey("repositories.id", ondelete="CASCADE"))
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id", ondelete="CASCADE"))
    kind: Mapped[str] = mapped_column(String(32))  # func|class|method|var
    name: Mapped[str] = mapped_column(String(255))
    signature: Mapped[str] = mapped_column(Text)
    start_line: Mapped[int] = mapped_column(Integer)
    end_line: Mapped[int] = mapped_column(Integer)
    docstring: Mapped[str | None] = mapped_column(Text, nullable=True)
    parents: Mapped[dict | None] = mapped_column(JSON, default=None)
    decorators: Mapped[dict | None] = mapped_column(JSON, default=None)

    repo: Mapped[Repository] = relationship(back_populates="symbols")
    file: Mapped[File] = relationship(back_populates="symbols")

class Chunk(Base):
    __tablename__ = "chunks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    repo_id: Mapped[int] = mapped_column(ForeignKey("repositories.id", ondelete="CASCADE"))
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id", ondelete="CASCADE"))
    start_line: Mapped[int] = mapped_column(Integer)
    end_line: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    meta: Mapped[dict | None] = mapped_column(JSON, default=None)
    embedding_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

    repo: Mapped[Repository] = relationship(back_populates="chunks")
    file: Mapped[File] = relationship(back_populates="chunks")

class Reference(Base):
    __tablename__ = "refs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    repo_id: Mapped[int] = mapped_column(ForeignKey("repositories.id", ondelete="CASCADE"))
    from_symbol_id: Mapped[int] = mapped_column(ForeignKey("symbols.id", ondelete="CASCADE"))
    to_symbol_id: Mapped[int] = mapped_column(ForeignKey("symbols.id", ondelete="CASCADE"))
    type: Mapped[str] = mapped_column(String(32))  # call|import|inherit|use
