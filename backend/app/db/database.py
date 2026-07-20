"""
SQLite database engine and session management via SQLAlchemy.

SQLite stores structured metadata (repositories, uploaded files, chat
sessions, chat messages). It intentionally does NOT store embeddings —
those live in ChromaDB. This keeps concerns separated: SQLite = relational
bookkeeping, ChromaDB = vector search.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import get_settings

settings = get_settings()

# `check_same_thread=False` is required for SQLite when accessed from
# multiple FastAPI request threads/async workers.
engine = create_engine(
    f"sqlite:///{settings.sqlite_db_path}",
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session and closes it afterward."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables if they don't already exist. Called on startup."""
    # Import models here (not at module top) to avoid circular imports
    # while still registering them on Base.metadata before create_all().
    from app.db import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
