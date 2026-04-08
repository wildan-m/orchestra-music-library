"""Smoke tests for core catalog flows.

These tests spin up an in-memory SQLite database so they stay fast and never
touch the development data file.
"""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.models import Person, Playwright, Production, Script, ShelfLocation, production_people
from app.search import search_all


@pytest.fixture()
def session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, future=True)
    with SessionLocal() as s:
        yield s


def test_create_script_with_playwright(session):
    playwright = Playwright(name="Anton Chekhov")
    script = Script(title="The Cherry Orchard", playwright=playwright)
    session.add_all([playwright, script])
    session.commit()

    fetched = session.query(Script).filter_by(title="The Cherry Orchard").one()
    assert fetched.playwright.name == "Anton Chekhov"


def test_shelf_lookup(session):
    shelf = ShelfLocation(code="A-03-14", label="Aisle A")
    script = Script(title="Hamlet", shelf_location=shelf)
    session.add_all([shelf, script])
    session.commit()

    found = session.query(ShelfLocation).filter_by(code="A-03-14").one()
    assert len(found.scripts) == 1
    assert found.scripts[0].title == "Hamlet"


def test_production_links_cast_with_roles(session):
    script = Script(title="Hamlet")
    production = Production(title="Hamlet", script=script)
    marcus = Person(name="Marcus Lee")
    session.add_all([script, production, marcus])
    session.flush()

    session.execute(
        production_people.insert().values(
            production_id=production.id,
            person_id=marcus.id,
            role_type="actor",
            role_name="Hamlet",
        )
    )
    session.commit()

    reloaded = session.query(Production).one()
    assert len(reloaded.people) == 1
    assert reloaded.people[0].name == "Marcus Lee"


def test_search_matches_across_types(session):
    playwright = Playwright(name="William Shakespeare")
    script = Script(title="Hamlet", playwright=playwright)
    session.add_all([playwright, script])
    session.commit()

    hits_script = search_all(session, "Hamlet")
    hits_author = search_all(session, "Shakespeare")

    kinds = {h.kind for h in hits_script}
    assert "script" in kinds
    assert any(h.kind == "playwright" for h in hits_author)


def test_archiving_script_preserves_productions(session):
    script = Script(title="Hamlet")
    production = Production(title="Hamlet revival", script=script)
    session.add_all([script, production])
    session.commit()

    script.archived = True
    session.commit()

    # The production should still resolve to the now-archived script.
    assert production.script is not None
    assert production.script.archived is True
