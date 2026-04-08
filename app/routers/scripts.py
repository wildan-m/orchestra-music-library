"""Script CRUD routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_session
from ..models import Playwright, Publisher, Script, ShelfLocation

router = APIRouter(prefix="/scripts", tags=["scripts"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def list_scripts(request: Request, session: Session = Depends(get_session)):
    stmt = (
        select(Script)
        .where(Script.archived.is_(False))
        .options(selectinload(Script.playwright), selectinload(Script.shelf_location))
        .order_by(Script.title)
    )
    scripts = session.execute(stmt).scalars().all()
    return templates.TemplateResponse(
        "scripts_list.html", {"request": request, "scripts": scripts}
    )


@router.get("/new")
def new_script(request: Request, session: Session = Depends(get_session)):
    playwrights = session.execute(select(Playwright).order_by(Playwright.name)).scalars().all()
    publishers = session.execute(select(Publisher).order_by(Publisher.name)).scalars().all()
    shelves = session.execute(select(ShelfLocation).order_by(ShelfLocation.code)).scalars().all()
    return templates.TemplateResponse(
        "script_form.html",
        {
            "request": request,
            "playwrights": playwrights,
            "publishers": publishers,
            "shelves": shelves,
            "script": None,
        },
    )


@router.post("")
def create_script(
    title: str = Form(...),
    original_language: str = Form("English"),
    genre: str = Form(""),
    playwright_id: int = Form(None),
    publisher_id: int = Form(None),
    shelf_location_id: int = Form(None),
    cast_size_min: int = Form(None),
    cast_size_max: int = Form(None),
    runtime_minutes: int = Form(None),
    synopsis: str = Form(""),
    session: Session = Depends(get_session),
):
    script = Script(
        title=title.strip(),
        original_language=original_language.strip() or "English",
        genre=genre.strip() or None,
        playwright_id=playwright_id,
        publisher_id=publisher_id,
        shelf_location_id=shelf_location_id,
        cast_size_min=cast_size_min,
        cast_size_max=cast_size_max,
        runtime_minutes=runtime_minutes,
        synopsis=synopsis.strip() or None,
    )
    session.add(script)
    session.commit()
    session.refresh(script)
    return RedirectResponse(url=f"/scripts/{script.id}", status_code=303)


@router.get("/{script_id}")
def show_script(script_id: int, request: Request, session: Session = Depends(get_session)):
    script = session.get(Script, script_id)
    if script is None:
        raise HTTPException(status_code=404, detail="Script not found")
    return templates.TemplateResponse(
        "script_detail.html", {"request": request, "script": script}
    )
