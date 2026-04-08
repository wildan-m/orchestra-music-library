"""Unified search endpoint that returns both HTML and JSON."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..db import get_session
from ..search import search_all

router = APIRouter(tags=["search"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/search")
def search(
    request: Request,
    q: str = "",
    format: str = "html",
    session: Session = Depends(get_session),
):
    hits = search_all(session, q)
    if format == "json":
        return JSONResponse(
            {"query": q, "hits": [hit.model_dump() for hit in hits]}
        )
    return templates.TemplateResponse(
        "search_results.html", {"request": request, "query": q, "hits": hits}
    )
