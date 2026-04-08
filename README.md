# Script Shelf - Regional Theater Script & Production Library

Script Shelf is the internal catalog used by the Northfield Theater Company to
track the scripts, playwrights, directors, productions, and physical shelf
locations of their script library. Before this, the library lived in a single
Excel file and a clipboard list taped to the shelf.

The app is a small FastAPI service with Jinja templates and SQLite. It runs on
the shared office machine and is used by two librarians and a handful of
stage managers. The UI is intentionally calm and oversized because the primary
users are not daily computer users.

## What it tracks

- **Playwrights** - biographical info, contact details for licensed rights
- **Scripts** - title, language, genre, cast size, run time, licensing agent
- **Directors** - resident and guest directors linked to productions
- **Publishers & rights holders** - who licenses the script, agreement notes
- **Shelf locations** - physical location of the paper script in the library
  (e.g. `A-03-14` = Aisle A, Bay 03, Shelf 14)
- **Productions** - a specific staging of a script, linked to one script, one
  director, and many cast members
- **Seasons** - a grouping of productions (e.g. `2025-2026 Main Stage`)
- **Cast & crew** - actors, designers, and stage managers tagged to productions

Everything is interlinked so a librarian can start from any entity and walk
through to any related record.

## Design goals

1. **Search over click.** A single top bar searches across scripts, playwrights,
   directors, and productions. Results open directly in one click.
2. **Clear overviews.** List views use large type, generous spacing, and no
   sidebar noise.
3. **Easy entry.** Adding a new production is a single form with autocomplete
   for the script, director, and cast members.
4. **Physical to digital link.** Every script record has its shelf location
   printed on its detail page so staff can walk straight to the paper copy.

## Stack

- Python 3.11
- FastAPI for routing and forms
- SQLAlchemy 2.0 for the ORM
- SQLite for storage
- Jinja2 for server-rendered templates
- Alembic for migrations
- Pytest for tests

## Running locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.seed          # loads a small set of example data
uvicorn app.main:app --reload
```

Open `http://localhost:8000/`.

## Data model (entity relationships)

- Playwright 1..* Script
- Publisher 1..* Script
- Script 1..* Production
- Director 1..* Production
- Season 1..* Production
- Production *..* Person (cast and crew, with role type)
- Script 1..1 ShelfLocation (nullable if script exists in licensed-only form)

See `app/models.py` for the full SQLAlchemy definitions.

## Routes

| Method | Path                        | What it does                               |
| ------ | --------------------------- | ------------------------------------------ |
| GET    | `/`                         | Dashboard with recent productions          |
| GET    | `/search?q=...`             | Unified search                             |
| GET    | `/scripts`                  | List all scripts                           |
| GET    | `/scripts/{id}`             | Script detail with linked productions      |
| POST   | `/scripts`                  | Create a new script                        |
| GET    | `/playwrights/{id}`         | Playwright detail with linked scripts      |
| GET    | `/productions/{id}`         | Production detail with cast and crew       |
| POST   | `/productions`              | Create a new production                    |
| GET    | `/seasons/{id}`             | Season overview                            |
| GET    | `/shelf/{code}`             | Look up a script by its physical location  |

## Tests

```bash
pytest
```

The test suite covers:

- Creating a script, a production, and linking cast members
- Searching across entity types
- Shelf code lookup
- Cascade behavior when a script is archived
