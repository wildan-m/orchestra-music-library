"""Pydantic schemas for form parsing and JSON output.

Kept small on purpose - the UI is server-rendered HTML, so only the endpoints
that might be used by other internal tools need Pydantic models.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field


class ScriptIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    original_language: str = "English"
    genre: Optional[str] = None
    cast_size_min: Optional[int] = None
    cast_size_max: Optional[int] = None
    runtime_minutes: Optional[int] = None
    synopsis: Optional[str] = None
    playwright_id: Optional[int] = None
    publisher_id: Optional[int] = None
    shelf_location_id: Optional[int] = None


class ScriptOut(ScriptIn):
    id: int
    archived: bool

    class Config:
        from_attributes = True


class ProductionIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    opening_date: Optional[date] = None
    closing_date: Optional[date] = None
    notes: Optional[str] = None
    script_id: Optional[int] = None
    season_id: Optional[int] = None


class ProductionOut(ProductionIn):
    id: int

    class Config:
        from_attributes = True


class SearchHit(BaseModel):
    kind: str  # "script" | "playwright" | "production" | "person"
    id: int
    title: str
    subtitle: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    hits: List[SearchHit]
