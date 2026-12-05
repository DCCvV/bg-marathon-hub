"""Beogradski maraton - FastAPI + Jinja2 + SQLite.

Tri rute (/, /runners, /register) dele isti layout. Trkaci se cuvaju u
SQLite bazi, sa punim CRUD-om i vezom na okrepne stanice.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Mapping
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.db import (
    create_runner,
    delete_runner,
    get_checkpoint,
    get_runner,
    get_stats,
    init_db,
    list_checkpoints,
    list_runners,
    update_runner,
)

BASE_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Beogradski maraton · Trkački hub",
    description="Probni sajt Beogradskog maratona — FastAPI, Jinja2 i SQLite.",
    version="0.6.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

RACE_DATE_LABEL = "nedelja, 18. april 2027."
RACE_DATE_IN = "u nedelju, 18. aprila 2027"
SITE_YEAR = 2026
SHIRT_SIZES = ["XS", "S", "M", "L", "XL", "XXL"]

CATEGORIES: list[dict[str, Any]] = [
    {
        "slug": "marathon",
        "name": "Maraton",
        "distance": "42,195 km",
        "start": "08.00",
        "cutoff": "6 h",
        "fee": 4500,
    },
    {
        "slug": "half",
        "name": "Polumaraton",
        "distance": "21,1 km",
        "start": "09.00",
        "cutoff": "3 h",
        "fee": 3500,
    },
    {
        "slug": "10k",
        "name": "Trka zadovoljstva",
        "distance": "10 km",
        "start": "10.00",
        "cutoff": "1 h 45 min",
        "fee": 2500,
    },
]

for _category in CATEGORIES:
    _category["fee_label"] = f"{_category['fee']:,}".replace(",", ".") + " RSD"

CATEGORY_NAMES = [category["name"] for category in CATEGORIES]
CATEGORY_SLUGS = {category["name"]: category["slug"] for category in CATEGORIES}

VOLUNTEER_ROLES: list[dict[str, str]] = [
    {
        "count": "200",
        "title": "Okrepne stanice",
        "detail": "Voda, izotonik i gelovi.",
    },
    {
        "count": "120",
        "title": "Redari na stazi",
        "detail": "Raskrsnice i ciljni kanal.",
    },
    {
        "count": "80",
        "title": "Cilj i medalje",
        "detail": "Doček finišera i medalje.",
    },
    {
        "count": "60",
        "title": "Garderoba i info",
        "detail": "Garderoba, info i izgubljeno-naleženo.",
    },
]

ENTRY_INCLUDES: list[str] = [
    "Startni paket sa čipom",
    "Medalja za finišere",
    "Tehnička majica",
    "Obrok posle trke",
    "Medicinska podrška",
]


def km_label(value: float) -> str:
    """Pretvara kilometrazu u srpski zapis, npr. 42.195 -> 42,195."""
    text = f"{float(value):.3f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def date_sr(value: str) -> str:
    """Pretvara ISO datum iz SQLite-a u zapis DD.MM.YYYY."""
    try:
        year, month, day = value[:10].split("-")
    except (ValueError, AttributeError):
        return str(value)
    return f"{day}.{month}.{year}."


templates.env.filters["km"] = km_label
templates.env.filters["date_sr"] = date_sr


def category_name(value: str) -> str:
    """Prihvata slug ili naziv kategorije i vraca pun naziv."""
    for category in CATEGORIES:
        if value in (category["slug"], category["name"]):
            return category["name"]
    return "Maraton"


def base_context() -> dict[str, Any]:
    """Podaci koji su isti za sve tri rute."""
    return {
        "race_date_label": RACE_DATE_LABEL,
        "race_date_in": RACE_DATE_IN,
        "site_year": SITE_YEAR,
        "categories": CATEGORIES,
        "category_slugs": CATEGORY_SLUGS,
        "checkpoints": list_checkpoints(),
        "volunteer_roles": VOLUNTEER_ROLES,
        "shirt_sizes": SHIRT_SIZES,
    }


def render(request: Request, template_name: str, **context: Any) -> HTMLResponse:
    """Spaja zajednicki kontekst sa podacima konkretne rute."""
    shared: dict[str, Any] = {
        "form": {},
        "error": None,
        "created_runner": None,
        "edit_runner": None,
        "edit_form": None,
        "edit_error": None,
        "deleted": False,
        "q": "",
        "category_filter": "",
    }
    shared.update(base_context())
    shared.update(context)
    return templates.TemplateResponse(request, template_name, shared)


def parse_runner_form(
    raw: Mapping[str, Any],
) -> tuple[dict[str, Any], str | None]:
    """Normalizuje podatke iz forme i vraca vrednosti i eventualnu gresku."""
    values: dict[str, Any] = {
        "full_name": str(raw.get("full_name", "")).strip(),
        "email": str(raw.get("email", "")).strip().lower(),
        "category": str(raw.get("category", "")).strip(),
        "club": str(raw.get("club", "")).strip(),
        "shirt_size": str(raw.get("shirt_size", "")).strip(),
        "volunteer": 1 if raw.get("volunteer") else 0,
        "checkpoint_id": str(raw.get("checkpoint_id", "")).strip(),
    }

    error: str | None = None
    if not values["full_name"]:
        error = "Ime i prezime je obavezno."
    elif (
        "@" not in values["email"]
        or "." not in values["email"].rsplit("@", 1)[-1]
    ):
        error = "Unesi ispravnu imejl adresu."
    elif values["category"] not in CATEGORY_NAMES:
        error = "Izaberi kategoriju."
    elif not values["checkpoint_id"].isdigit() or not get_checkpoint(
        int(values["checkpoint_id"])
    ):
        # Provera pre upisa cuva strani kljuc i kada se zaobilazi HTML forma.
        error = "Izaberi okrepnu stanicu."
    elif values["shirt_size"] and values["shirt_size"] not in SHIRT_SIZES:
        error = "Izaberi ispravnu veličinu majice."

    if error:
        return values, error

    # Tek posle provere pretvaramo stanicu u broj za SQLite.
    values["checkpoint_id"] = int(values["checkpoint_id"])
    return values, None


def edit_form_from_runner(runner: dict[str, Any]) -> dict[str, Any]:
    """Priprema postojece podatke za popunjenu formu izmene."""
    return {
        "full_name": runner["full_name"],
        "email": runner["email"],
        "category": runner["category"],
        "club": runner["club"],
        "shirt_size": runner["shirt_size"],
        "volunteer": runner["volunteer"],
        "checkpoint_id": runner["checkpoint_id"],
    }


@app.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    return render(request, "index.html", page="home")


@app.get("/runners", response_class=HTMLResponse)
def runners(
    request: Request,
    q: str = "",
    category: str = "",
    edit: int | None = None,
    deleted: int = 0,
) -> HTMLResponse:
    category_filter = category if category in CATEGORY_NAMES else ""
    edit_runner = get_runner(edit) if edit else None
    edit_form = edit_form_from_runner(edit_runner) if edit_runner else None
    return render(
        request,
        "runners.html",
        page="runners",
        runners=list_runners(q.strip(), category_filter),
        stats=get_stats(),
        q=q,
        category_filter=category_filter,
        edit_runner=edit_runner,
        edit_form=edit_form,
        deleted=bool(deleted),
    )


@app.post("/runners/{runner_id}/update")
async def runner_update(runner_id: int, request: Request) -> HTMLResponse:
    existing = get_runner(runner_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Trkač nije pronađen.")

    raw = await request.form()
    data, error = parse_runner_form(raw)
    if error:
        return render(
            request,
            "runners.html",
            page="runners",
            runners=list_runners(),
            edit_runner=existing,
            edit_form=data,
            edit_error=error,
        )

    # Unique email u SQLite-u je poslednja linija odbrane; gresku vracamo u formu.
    try:
        update_runner(runner_id, data)
    except sqlite3.IntegrityError:
        return render(
            request,
            "runners.html",
            page="runners",
            runners=list_runners(),
            edit_runner=existing,
            edit_form=data,
            edit_error="Imejl adresa je već prijavljena.",
        )

    return RedirectResponse(url="/runners", status_code=303)


@app.post("/runners/{runner_id}/delete")
def runner_delete(runner_id: int) -> RedirectResponse:
    if delete_runner(runner_id) == 0:
        raise HTTPException(status_code=404, detail="Trkač nije pronađen.")
    return RedirectResponse(url="/runners?deleted=1", status_code=303)


@app.get("/register", response_class=HTMLResponse)
def register(
    request: Request,
    category: str = "",
    created: int | None = None,
) -> HTMLResponse:
    created_runner = get_runner(created) if created else None
    return render(
        request,
        "register.html",
        page="register",
        selected_category=category_name(category),
        included=ENTRY_INCLUDES,
        created_runner=created_runner,
    )


@app.post("/register", response_class=HTMLResponse)
async def register_submit(request: Request) -> HTMLResponse:
    raw = await request.form()
    data, error = parse_runner_form(raw)
    if error:
        return render(
            request,
            "register.html",
            page="register",
            selected_category=category_name(data["category"]),
            included=ENTRY_INCLUDES,
            error=error,
            form=data,
        )

    # Unique email u SQLite-u je poslednja linija odbrane; gresku vracamo u formu.
    try:
        runner_id = create_runner(data)
    except sqlite3.IntegrityError:
        return render(
            request,
            "register.html",
            page="register",
            selected_category=category_name(data["category"]),
            included=ENTRY_INCLUDES,
            error="Imejl adresa je već prijavljena.",
            form=data,
        )

    return RedirectResponse(url=f"/register?created={runner_id}", status_code=303)
