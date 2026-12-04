"""Beogradski maraton — probni trkački hub (FastAPI + Jinja2).

Tri stranice (/, /runners, /register) dele zajednički layout. Podaci su
u memoriji; nema baze, CRUD-a ni pune validacije forme.
"""

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="Beogradski maraton · Trkački hub",
    description="Probni sajt Beogradskog maratona — FastAPI + Jinja2.",
    version="0.3.0",
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

RACE_DATE_LABEL = "nedelja, 18. april 2027."
RACE_DATE_IN = "u nedelju, 18. aprila 2027."
SITE_YEAR = 2026

CATEGORIES: list[dict[str, Any]] = [
    {
        "slug": "marathon",
        "name": "Maraton",
        "distance": "42,195 km",
        "start": "08.00",
        "cutoff": "6 h",
        "fee": 4500,
        "blurb": "Ceo gradski krug od Bulevara kralja Aleksandra do Terazija.",
    },
    {
        "slug": "half",
        "name": "Polumaraton",
        "distance": "21,1 km",
        "start": "09.00",
        "cutoff": "3 h",
        "fee": 3500,
        "blurb": "Novi Beograd, obala Save i završnica preko Brankovog mosta.",
    },
    {
        "slug": "10k",
        "name": "Trka zadovoljstva",
        "distance": "10 km",
        "start": "10.00",
        "cutoff": "1 h 45 min",
        "fee": 2500,
        "blurb": "Kratka gradska trka kroz Slaviju i stari grad do Terazija.",
    },
]

for _category in CATEGORIES:
    _category["fee_label"] = f"{_category['fee']:,}".replace(",", ".") + " RSD"

CHECKPOINTS: list[dict[str, str]] = [
    {
        "km": "0,0",
        "name": "Start · Bulevar kralja Aleksandra / Resavska",
        "services": "Talasi A–D · 08.00",
    },
    {
        "km": "2,5",
        "name": "Slavija",
        "services": "Voda · Hitna pomoć",
    },
    {
        "km": "5,0",
        "name": "Autokomanda",
        "services": "Voda · Toaleti",
    },
    {
        "km": "10,5",
        "name": "Ada Ciganlija",
        "services": "Voda · Gelovi",
    },
    {
        "km": "16,0",
        "name": "Novi Beograd · Bulevar Mihajla Pupina",
        "services": "Voda · Izotonik",
    },
    {
        "km": "24,0",
        "name": "Brankov most",
        "services": "Voda · Hitna pomoć",
    },
    {
        "km": "30,5",
        "name": "Dorćol · Kalemegdan",
        "services": "Voda · Gelovi",
    },
    {
        "km": "37,0",
        "name": "Slavija (drugi prolaz)",
        "services": "Voda · Kola",
    },
    {
        "km": "42,195",
        "name": "Cilj · Terazije",
        "services": "Medalje · Garderoba",
    },
]

VOLUNTEER_ROLES: list[dict[str, str]] = [
    {
        "count": "200",
        "title": "Okrepne stanice",
        "detail": "Deljenje vode, izotonika i gelova duž staze.",
    },
    {
        "count": "120",
        "title": "Redari na stazi",
        "detail": "Bezbednost trkača na raskrsnicama i u ciljnom kanalu.",
    },
    {
        "count": "80",
        "title": "Cilj i medalje",
        "detail": "Doček finišera i medalja oko vrata.",
    },
    {
        "count": "60",
        "title": "Garderoba i info",
        "detail": "Garderobni šator, izgubljeno-naleženo i info pult.",
    },
]

ENTRY_INCLUDES: list[str] = [
    "Startni paket sa čipom i startnim brojem",
    "Medalja za finišere",
    "Tehnička majica",
    "Obrok i osveženje posle trke",
    "Medicinska podrška duž staze",
]

RUNNERS: list[dict[str, str]] = [
    {
        "name": "Milica Jovanović",
        "city": "Beograd",
        "club": "ŽAK Crvena zvezda",
        "bib": "1042",
        "category": "Maraton",
        "category_slug": "marathon",
        "role": "Elita",
        "wave": "A",
        "pb": "2:58:41",
    },
    {
        "name": "Nikola Petrović",
        "city": "Novi Sad",
        "club": "AK Vojvodina",
        "bib": "2117",
        "category": "Polumaraton",
        "category_slug": "half",
        "role": "Vodič tempa 1:30",
        "wave": "A",
        "pb": "1:18:05",
    },
    {
        "name": "Ana Marković",
        "city": "Beograd",
        "club": "Beogradski trkači",
        "bib": "3208",
        "category": "Trka zadovoljstva",
        "category_slug": "10k",
        "role": "Trkač",
        "wave": "B",
        "pb": "0:44:12",
    },
    {
        "name": "Stefan Ilić",
        "city": "Niš",
        "club": "AK Niš",
        "bib": "1088",
        "category": "Maraton",
        "category_slug": "marathon",
        "role": "Trkač",
        "wave": "B",
        "pb": "3:12:27",
    },
    {
        "name": "Jovana Stanković",
        "city": "Kragujevac",
        "club": "AK Šumadija",
        "bib": "2244",
        "category": "Polumaraton",
        "category_slug": "half",
        "role": "Trkač",
        "wave": "C",
        "pb": "1:29:50",
    },
    {
        "name": "Marko Đorđević",
        "city": "Beograd",
        "club": "BSK",
        "bib": "1015",
        "category": "Maraton",
        "category_slug": "marathon",
        "role": "Vodič tempa 3:15",
        "wave": "A",
        "pb": "2:47:03",
    },
    {
        "name": "Sara Kovačević",
        "city": "Subotica",
        "club": "AK Spartak",
        "bib": "3311",
        "category": "Trka zadovoljstva",
        "category_slug": "10k",
        "role": "Trkač",
        "wave": "C",
        "pb": "0:47:33",
    },
    {
        "name": "Luka Nikolić",
        "city": "Pančevo",
        "club": "Pančevo trči",
        "bib": "2190",
        "category": "Polumaraton",
        "category_slug": "half",
        "role": "Trkač",
        "wave": "B",
        "pb": "1:22:44",
    },
    {
        "name": "Ivana Radovanović",
        "city": "Beograd",
        "club": "ŽAK Partizan",
        "bib": "1063",
        "category": "Maraton",
        "category_slug": "marathon",
        "role": "Trkač",
        "wave": "C",
        "pb": "3:05:16",
    },
    {
        "name": "Petar Simić",
        "city": "Zrenjanin",
        "club": "AK Begej",
        "bib": "3254",
        "category": "Trka zadovoljstva",
        "category_slug": "10k",
        "role": "Trkač",
        "wave": "A",
        "pb": "0:41:58",
    },
    {
        "name": "Mina Tomić",
        "city": "Beograd",
        "club": "Terazijski trkački klub",
        "bib": "3377",
        "category": "Trka zadovoljstva",
        "category_slug": "10k",
        "role": "Trkač",
        "wave": "B",
        "pb": "0:52:20",
    },
    {
        "name": "Vuk Šarić",
        "city": "Valjevo",
        "club": "Valjevo trči",
        "bib": "1129",
        "category": "Maraton",
        "category_slug": "marathon",
        "role": "Trkač",
        "wave": "D",
        "pb": "2:55:20",
    },
]


def render(request: Request, template_name: str, **context: Any) -> HTMLResponse:
    """Render a template with the shared context every page needs."""
    shared: dict[str, Any] = {
        "race_date_label": RACE_DATE_LABEL,
        "race_date_in": RACE_DATE_IN,
        "site_year": SITE_YEAR,
        "categories": CATEGORIES,
        "checkpoints": CHECKPOINTS,
        "volunteer_roles": VOLUNTEER_ROLES,
        "form": {},
        "submitted": False,
    }
    shared.update(context)
    return templates.TemplateResponse(request, template_name, shared)


@app.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    return render(request, "index.html", page="home")


@app.get("/runners", response_class=HTMLResponse)
def runners(request: Request) -> HTMLResponse:
    return render(
        request,
        "runners.html",
        page="runners",
        runners=RUNNERS,
        runner_count=len(RUNNERS),
        club_count=len({runner["club"] for runner in RUNNERS}),
        city_count=len({runner["city"] for runner in RUNNERS}),
    )


@app.get("/register", response_class=HTMLResponse)
def register(request: Request) -> HTMLResponse:
    selected = request.query_params.get("category", "marathon")
    if selected not in {category["slug"] for category in CATEGORIES}:
        selected = "marathon"
    return render(
        request,
        "register.html",
        page="register",
        selected_category=selected,
        included=ENTRY_INCLUDES,
    )


@app.post("/register", response_class=HTMLResponse)
async def register_submit(request: Request) -> HTMLResponse:
    """Prikazuje unete podatke samo u probne svrhe — ništa se ne čuva."""
    raw = await request.form()
    form = {key: str(value) for key, value in raw.items()}
    category = next(
        (item for item in CATEGORIES if item["slug"] == form.get("category")),
        None,
    )
    form["category_label"] = category["name"] if category else "Trkačka prijava"
    return render(
        request,
        "register.html",
        page="register",
        selected_category=form.get("category", "marathon"),
        included=ENTRY_INCLUDES,
        submitted=True,
        form=form,
    )
