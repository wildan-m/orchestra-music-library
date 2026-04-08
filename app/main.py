"""FastAPI application entry point for Script Shelf."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .db import Base, engine
from .routers import productions, scripts, search, seasons, shelf

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Script Shelf")

# Static files and templates
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# Tables are created eagerly so a fresh checkout works without running Alembic.
# Alembic is still the source of truth for production deploys.
Base.metadata.create_all(bind=engine)


@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


app.include_router(scripts.router)
app.include_router(productions.router)
app.include_router(seasons.router)
app.include_router(search.router)
app.include_router(shelf.router)
