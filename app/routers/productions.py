"""Production CRUD and cast/crew linking routes."""

from __future__ import annotations

from datetime import date as date_type
from typing import List, Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_session
from ..models import Person, Production, Script, Season, production_people

router = APIRouter(prefix="/productions", tags=["productions"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def list_productions(request: Request, session: Session = Depends(get_session)):
    stmt = (
        select(Production)
        .options(selectinload(Production.script), selectinload(Production.season))
        .order_by(Production.opening_date.desc().nulls_last())
    )
    productions = session.execute(stmt).scalars().all()
    return templates.TemplateResponse(
        "productions_list.html", {"request": request, "productions": productions}
    )


@router.get("/new")
def new_production(request: Request, session: Session = Depends(get_session)):
    scripts = session.execute(select(Script).order_by(Script.title)).scalars().all()
    seasons = session.execute(
        select(Season).order_by(Season.year_start.desc())
    ).scalars().all()
    people = session.execute(select(Person).order_by(Person.name)).scalars().all()
    return templates.TemplateResponse(
        "production_form.html",
        {
            "request": request,
            "scripts": scripts,
            "seasons": seasons,
            "people": people,
        },
    )


def _parse_date(value: str) -> Optional[date_type]:
    if not value:
        return None
    return date_type.fromisoformat(value)


@router.post("")
def create_production(
    title: str = Form(...),
    script_id: Optional[int] = Form(None),
    season_id: Optional[int] = Form(None),
    opening_date: str = Form(""),
    closing_date: str = Form(""),
    notes: str = Form(""),
    cast_person_ids: List[int] = Form(default_factory=list),
    cast_roles: List[str] = Form(default_factory=list),
    session: Session = Depends(get_session),
):
    production = Production(
        title=title.strip(),
        script_id=script_id,
        season_id=season_id,
        opening_date=_parse_date(opening_date),
        closing_date=_parse_date(closing_date),
        notes=notes.strip() or None,
    )
    session.add(production)
    session.flush()  # assigns production.id

    # Link people with their roles. cast_person_ids and cast_roles line up
    # by index. Extra/empty entries are ignored.
    for person_id, role_name in zip(cast_person_ids, cast_roles):
        if not person_id:
            continue
        session.execute(
            production_people.insert().values(
                production_id=production.id,
                person_id=person_id,
                role_type="actor",
                role_name=role_name or None,
            )
        )

    session.commit()
    session.refresh(production)
    return RedirectResponse(url=f"/productions/{production.id}", status_code=303)


@router.get("/{production_id}")
def show_production(
    production_id: int, request: Request, session: Session = Depends(get_session)
):
    production = session.get(Production, production_id)
    if production is None:
        raise HTTPException(status_code=404, detail="Production not found")
    return templates.TemplateResponse(
        "production_detail.html", {"request": request, "production": production}
    )
