"""Physical shelf lookup routes.

Lets a stage manager standing in front of the shelves type a code like
`A-03-14` and jump straight to the script stored there.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_session
from ..models import ShelfLocation

router = APIRouter(prefix="/shelf", tags=["shelf"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/{code}")
def lookup_shelf(
    code: str, request: Request, session: Session = Depends(get_session)
):
    normalized = code.strip().upper()
    stmt = (
        select(ShelfLocation)
        .where(ShelfLocation.code == normalized)
        .options(selectinload(ShelfLocation.scripts))
    )
    location = session.execute(stmt).scalars().first()
    if location is None:
        raise HTTPException(status_code=404, detail=f"No shelf matches {normalized}")
    return templates.TemplateResponse(
        "shelf_detail.html", {"request": request, "location": location}
    )
