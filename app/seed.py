"""Load a small set of example data so the app is usable immediately after
a fresh checkout. Safe to run multiple times."""

from __future__ import annotations

from datetime import date

from .db import Base, SessionLocal, engine
from .models import (
    Person,
    Playwright,
    Production,
    Publisher,
    Script,
    Season,
    ShelfLocation,
    production_people,
)


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        if session.query(Script).count() > 0:
            print("Database already contains data; skipping seed.")
            return

        # Playwrights
        shakespeare = Playwright(name="William Shakespeare", birth_year=1564, death_year=1616, country="England")
        chekhov = Playwright(name="Anton Chekhov", birth_year=1860, death_year=1904, country="Russia")
        parks = Playwright(name="Suzan-Lori Parks", birth_year=1963, country="United States")
        session.add_all([shakespeare, chekhov, parks])

        # Publishers
        samuel_french = Publisher(name="Concord Theatricals", contact_email="licensing@concordtheatricals.com")
        dramatists = Publisher(name="Dramatists Play Service")
        session.add_all([samuel_french, dramatists])

        # Shelves
        shelf_a = ShelfLocation(code="A-01-01", label="Aisle A, Bay 1, Shelf 1")
        shelf_b = ShelfLocation(code="A-03-14", label="Aisle A, Bay 3, Shelf 14")
        shelf_c = ShelfLocation(code="B-02-05", label="Aisle B, Bay 2, Shelf 5")
        session.add_all([shelf_a, shelf_b, shelf_c])

        session.flush()

        # Scripts
        hamlet = Script(
            title="Hamlet",
            playwright=shakespeare,
            publisher=samuel_french,
            shelf_location=shelf_a,
            genre="Tragedy",
            runtime_minutes=240,
            cast_size_min=14,
            cast_size_max=30,
            synopsis="A prince returns home to find his father dead and his uncle on the throne.",
        )
        seagull = Script(
            title="The Seagull",
            playwright=chekhov,
            publisher=dramatists,
            shelf_location=shelf_b,
            genre="Drama",
            runtime_minutes=150,
            cast_size_min=13,
            cast_size_max=13,
        )
        topdog = Script(
            title="Topdog/Underdog",
            playwright=parks,
            publisher=dramatists,
            shelf_location=shelf_c,
            genre="Drama",
            runtime_minutes=120,
            cast_size_min=2,
            cast_size_max=2,
        )
        session.add_all([hamlet, seagull, topdog])

        # Seasons
        season = Season(name="Main Stage", year_start=2025, year_end=2026, venue="Northfield Playhouse")
        session.add(season)
        session.flush()

        # People
        director = Person(name="Jordan Reeves", email="jreeves@northfield.example")
        actor1 = Person(name="Marcus Lee")
        actor2 = Person(name="Ines Moreau")
        session.add_all([director, actor1, actor2])
        session.flush()

        # Production
        prod = Production(
            title="Hamlet",
            opening_date=date(2026, 1, 15),
            closing_date=date(2026, 2, 28),
            script=hamlet,
            season=season,
        )
        session.add(prod)
        session.flush()

        session.execute(
            production_people.insert(),
            [
                {
                    "production_id": prod.id,
                    "person_id": director.id,
                    "role_type": "director",
                    "role_name": None,
                },
                {
                    "production_id": prod.id,
                    "person_id": actor1.id,
                    "role_type": "actor",
                    "role_name": "Hamlet",
                },
                {
                    "production_id": prod.id,
                    "person_id": actor2.id,
                    "role_type": "actor",
                    "role_name": "Ophelia",
                },
            ],
        )

        session.commit()
        print("Seeded database with example data.")


if __name__ == "__main__":
    seed()
