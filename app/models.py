"""ORM models for the Script Shelf catalog.

Relationships are defined both directions so the templates can traverse from
any side of the graph without extra queries. Cascades are conservative:
deleting a script does NOT delete related productions; instead, productions
keep a copy of the script title as historical metadata.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import (
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


# Association table for cast/crew on a production. Each row has a role type
# so one person can appear as both "director" and "actor" across productions,
# or as multiple roles on the same production (e.g. writer + director).
production_people = Table(
    "production_people",
    Base.metadata,
    Column("production_id", ForeignKey("productions.id"), primary_key=True),
    Column("person_id", ForeignKey("people.id"), primary_key=True),
    Column("role_type", String(40), primary_key=True),  # actor, designer, etc.
    Column("role_name", String(120), nullable=True),    # "Hamlet", "Lighting"
)


class Playwright(Base):
    __tablename__ = "playwrights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    birth_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    death_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    scripts: Mapped[List["Script"]] = relationship(
        back_populates="playwright",
        cascade="save-update",
    )

    def __repr__(self) -> str:
        return f"<Playwright {self.name!r}>"


class Publisher(Base):
    __tablename__ = "publishers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_email: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    scripts: Mapped[List["Script"]] = relationship(back_populates="publisher")


class ShelfLocation(Base):
    """A physical slot on the library shelves.

    The code is `Aisle-Bay-Shelf`, for example `A-03-14`. Keeping locations
    as their own table makes it cheap to relabel a shelf without editing
    every script record.
    """

    __tablename__ = "shelf_locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    label: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    scripts: Mapped[List["Script"]] = relationship(back_populates="shelf_location")


class Script(Base):
    __tablename__ = "scripts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    original_language: Mapped[str] = mapped_column(String(80), default="English")
    genre: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    cast_size_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cast_size_max: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    runtime_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    synopsis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    playwright_id: Mapped[Optional[int]] = mapped_column(ForeignKey("playwrights.id"))
    publisher_id: Mapped[Optional[int]] = mapped_column(ForeignKey("publishers.id"))
    shelf_location_id: Mapped[Optional[int]] = mapped_column(ForeignKey("shelf_locations.id"))

    archived: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    playwright: Mapped[Optional[Playwright]] = relationship(back_populates="scripts")
    publisher: Mapped[Optional[Publisher]] = relationship(back_populates="scripts")
    shelf_location: Mapped[Optional[ShelfLocation]] = relationship(back_populates="scripts")
    productions: Mapped[List["Production"]] = relationship(back_populates="script")


class Season(Base):
    __tablename__ = "seasons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    year_start: Mapped[int] = mapped_column(Integer, nullable=False)
    year_end: Mapped[int] = mapped_column(Integer, nullable=False)
    venue: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    productions: Mapped[List["Production"]] = relationship(back_populates="season")

    __table_args__ = (UniqueConstraint("name", "year_start", name="uq_season_name_year"),)


class Person(Base):
    """Directors, actors, designers, and stage managers.

    Kept in one table because most people wear multiple hats across seasons.
    """

    __tablename__ = "people"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    productions: Mapped[List["Production"]] = relationship(
        secondary=production_people,
        back_populates="people",
    )


class Production(Base):
    __tablename__ = "productions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    opening_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    closing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    script_id: Mapped[Optional[int]] = mapped_column(ForeignKey("scripts.id"))
    season_id: Mapped[Optional[int]] = mapped_column(ForeignKey("seasons.id"))

    script: Mapped[Optional[Script]] = relationship(back_populates="productions")
    season: Mapped[Optional[Season]] = relationship(back_populates="productions")
    people: Mapped[List[Person]] = relationship(
        secondary=production_people,
        back_populates="productions",
    )

    @property
    def display_reference(self) -> str:
        """Short code used in dashboards, e.g. `2025-2026 Main 1 "Hamlet"`."""
        parts = []
        if self.season is not None:
            parts.append(f"{self.season.year_start}-{self.season.year_end}")
            if self.season.name:
                parts.append(self.season.name.split(" ")[0])
        parts.append(f'"{self.title}"')
        return " ".join(parts)
