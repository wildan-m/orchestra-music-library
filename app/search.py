"""Unified search across scripts, playwrights, productions, and people.

SQLite's LIKE is fast enough at this scale. If the catalog ever grows past a
few thousand records, swap the body of `search_all` for FTS5 without touching
the callers.
"""

from __future__ import annotations

from typing import List

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .models import Person, Playwright, Production, Script
from .schemas import SearchHit


def search_all(session: Session, query: str, limit: int = 25) -> List[SearchHit]:
    """Return hits across all searchable entity types.

    Scripts and playwrights rank first because they're the most common lookup.
    """
    if not query or not query.strip():
        return []

    q = f"%{query.strip()}%"
    hits: List[SearchHit] = []

    scripts = session.execute(
        select(Script).where(Script.title.ilike(q)).limit(limit)
    ).scalars().all()
    for s in scripts:
        subtitle = s.playwright.name if s.playwright else None
        hits.append(SearchHit(kind="script", id=s.id, title=s.title, subtitle=subtitle))

    playwrights = session.execute(
        select(Playwright).where(Playwright.name.ilike(q)).limit(limit)
    ).scalars().all()
    for p in playwrights:
        hits.append(SearchHit(kind="playwright", id=p.id, title=p.name, subtitle=p.country))

    productions = session.execute(
        select(Production).where(Production.title.ilike(q)).limit(limit)
    ).scalars().all()
    for pr in productions:
        subtitle = pr.script.title if pr.script else None
        hits.append(SearchHit(kind="production", id=pr.id, title=pr.title, subtitle=subtitle))

    people = session.execute(
        select(Person).where(Person.name.ilike(q)).limit(limit)
    ).scalars().all()
    for person in people:
        hits.append(SearchHit(kind="person", id=person.id, title=person.name))

    return hits[:limit]
