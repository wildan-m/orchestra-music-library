"""Database engine and session factory.

SQLite is enough for the library's traffic (two librarians plus occasional
reads from stage managers). The database file lives next to the app package
so backups can be taken with a simple file copy.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DB_PATH = Path(__file__).resolve().parent.parent / "script_shelf.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    """Declarative base used by every ORM model."""


def get_session() -> Iterator[Session]:
    """FastAPI dependency that yields a short-lived database session."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
