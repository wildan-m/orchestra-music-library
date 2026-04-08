"""Season routes - grouped overview of productions."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..db import get_session
from ..models import Season

router = APIRouter(prefix="/seasons", tags=["seasons"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/{season_id}")
def show_season(season_id: int, request: Request, session: Session = Depends(get_session)):
    season = session.get(Season, season_id)
    if season is None:
        raise HTTPException(status_code=404, detail="Season not found")
    return templates.TemplateResponse(
        "season_detail.html", {"request": request, "season": season}
    )
