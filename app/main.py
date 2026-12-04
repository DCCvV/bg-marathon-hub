"""Beogradski maraton — a small FastAPI + Jinja2 demo hub.

Step 1 scope: three responsive pages (/, /runners, /register) sharing a
common layout. Data is in-memory only; no database, CRUD or full form
validation yet.
"""

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="Beogradski maraton · Marathon Hub",
    description="Demo hub for the Belgrade Marathon — FastAPI + Jinja2.",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

RACE_DATE_ISO = "2027-04-18T08:00:00+02:00"
RACE_DATE_LABEL = "Sunday, 18 April 2027"
SITE_YEAR = 2026

CATEGORIES: list[dict[str, Any]] = [
    {
        "slug": "marathon",
        "name": "Marathon",
        "distance": "42.195 km",
        "start": "08:00",
        "cutoff": "6 h",
        "age": "18+",
        "fee": 4500,
        "featured": True,
        "blurb": (
            "The full Belgrade loop — from Bulevar kralja Aleksandra across "
            "the Sava and back to Terazije."
        ),
    },
    {
        "slug": "half",
        "name": "Half Marathon",
        "distance": "21.1 km",
        "start": "09:00",
        "cutoff": "3 h",
        "age": "18+",
        "fee": 3500,
        "featured": False,
        "blurb": (
            "A fast, flat city half with the Novi Beograd riverfront and a "
            "Brankov most finish push."
        ),
    },
    {
        "slug": "10k",
        "name": "10K City Run",
        "distance": "10 km",
        "start": "10:00",
        "cutoff": "1 h 45 min",
        "age": "16+",
        "fee": 2500,
        "featured": False,
        "blurb": (
            "The perfect first race: Slavija, the old town and a Terazije "
            "finish in front of a proper crowd."
        ),
    },
    {
        "slug": "kids",
        "name": "Kids Marathon",
        "distance": "1.5 km",
        "start": "11:30",
        "cutoff": "No cut-off",
        "age": "7–14",
        "fee": 1000,
        "featured": False,
        "blurb": (
            "A short, safe loop around Terazije for young runners, with a "
            "parent allowed on course."
        ),
    },
]

for _category in CATEGORIES:
    _category["fee_label"] = f"{_category['fee']:,}".replace(",", ".") + " RSD"

CHECKPOINTS: list[dict[str, str]] = [
    {
        "km": "0.0",
        "name": "Start · Bulevar kralja Aleksandra",
        "detail": "Corner with Resavska, beside the National Assembly.",
        "services": "Waves A–D · 08:00",
    },
    {
        "km": "2.5",
        "name": "Slavija",
        "detail": "The first climb of the day and the loudest corner on course.",
        "services": "Water · Medical",
    },
    {
        "km": "5.0",
        "name": "Autokomanda",
        "detail": "Settle into rhythm before the long run out towards the river.",
        "services": "Water · Toilets",
    },
    {
        "km": "10.5",
        "name": "Ada Ciganlija",
        "detail": "Across Most na Adi and onto the lake-side stretch.",
        "services": "Water · Gels · Sponges",
    },
    {
        "km": "16.0",
        "name": "Novi Beograd · Bulevar Mihajla Pupina",
        "detail": "Flat, wide and fast — use the crowds to hold your pace.",
        "services": "Water · Isotonic · Toilets",
    },
    {
        "km": "24.0",
        "name": "Brankov most",
        "detail": "The bridge crossing back into the city, with the fortress ahead.",
        "services": "Water · Medical",
    },
    {
        "km": "30.5",
        "name": "Dorćol · Kalemegdan",
        "detail": "Past the fortress walls and through the old town streets.",
        "services": "Water · Gels · Cola",
    },
    {
        "km": "37.0",
        "name": "Slavija (second pass)",
        "detail": "The last aid station before the run-in to Terazije.",
        "services": "Water · Cola · Medical",
    },
    {
        "km": "42.195",
        "name": "Finish · Terazije",
        "detail": "Medals, finisher photos and the post-race meal zone.",
        "services": "Finish · Baggage · Medical",
    },
]

VOLUNTEER_ROLES: list[dict[str, str]] = [
    {
        "count": "200",
        "title": "Aid stations",
        "detail": "Hand out water, isotonic and gels at nine checkpoints.",
    },
    {
        "count": "120",
        "title": "Course marshals",
        "detail": "Keep runners safe at corners, crossings and the finish chute.",
    },
    {
        "count": "80",
        "title": "Finish line & medals",
        "detail": "Welcome every runner home and hand out the 2027 medal.",
    },
    {
        "count": "40",
        "title": "Baggage & info",
        "detail": "Run the baggage tent, lost-and-found and the info desk.",
    },
    {
        "count": "30",
        "title": "Medical support",
        "detail": "Licensed medics and physios at stations and the finish.",
    },
    {
        "count": "50",
        "title": "Expo & registration",
        "detail": "Bib pickup, race packs and runner questions at the fair.",
    },
]

ENTRY_INCLUDES: list[str] = [
    "Chip-timed race entry and personalised bib",
    "Official 2027 finisher medal",
    "Technical finisher T-shirt",
    "Post-race meal and refreshments",
    "Medical support along the course",
    "Free city transport on race day",
    "Official race photos",
]

RUNNERS: list[dict[str, str]] = [
    {
        "name": "Milica Jovanović",
        "initials": "MJ",
        "city": "Beograd",
        "club": "ŽAK Crvena zvezda",
        "bib": "1042",
        "category": "Marathon",
        "category_slug": "marathon",
        "role": "Elite",
        "pb": "2:58:41",
        "age_group": "W 30–34",
    },
    {
        "name": "Nikola Petrović",
        "initials": "NP",
        "city": "Novi Sad",
        "club": "AK Vojvodina",
        "bib": "2117",
        "category": "Half Marathon",
        "category_slug": "half",
        "role": "Pacer 1:30",
        "pb": "1:18:05",
        "age_group": "M 25–29",
    },
    {
        "name": "Ana Marković",
        "initials": "AM",
        "city": "Beograd",
        "club": "Runners Belgrade",
        "bib": "3208",
        "category": "10K City Run",
        "category_slug": "10k",
        "role": "Runner",
        "pb": "0:44:12",
        "age_group": "W 25–29",
    },
    {
        "name": "Stefan Ilić",
        "initials": "SI",
        "city": "Niš",
        "club": "AK Niš",
        "bib": "1088",
        "category": "Marathon",
        "category_slug": "marathon",
        "role": "Runner",
        "pb": "3:12:27",
        "age_group": "M 35–39",
    },
    {
        "name": "Jovana Stanković",
        "initials": "JS",
        "city": "Kragujevac",
        "club": "Šumadija Trail",
        "bib": "2244",
        "category": "Half Marathon",
        "category_slug": "half",
        "role": "Runner",
        "pb": "1:29:50",
        "age_group": "W 30–34",
    },
    {
        "name": "Marko Đorđević",
        "initials": "MĐ",
        "city": "Beograd",
        "club": "BSK",
        "bib": "1015",
        "category": "Marathon",
        "category_slug": "marathon",
        "role": "Pacer 3:15",
        "pb": "2:47:03",
        "age_group": "M 40–44",
    },
    {
        "name": "Sara Kovačević",
        "initials": "SK",
        "city": "Subotica",
        "club": "AK Spartak",
        "bib": "3311",
        "category": "10K City Run",
        "category_slug": "10k",
        "role": "Runner",
        "pb": "0:47:33",
        "age_group": "W 20–24",
    },
    {
        "name": "Luka Nikolić",
        "initials": "LN",
        "city": "Pančevo",
        "club": "Pančevo Run",
        "bib": "2190",
        "category": "Half Marathon",
        "category_slug": "half",
        "role": "Runner",
        "pb": "1:22:44",
        "age_group": "M 30–34",
    },
    {
        "name": "Ivana Radovanović",
        "initials": "IR",
        "city": "Beograd",
        "club": "ŽAK Partizan",
        "bib": "1063",
        "category": "Marathon",
        "category_slug": "marathon",
        "role": "Runner",
        "pb": "3:05:16",
        "age_group": "W 35–39",
    },
    {
        "name": "Petar Simić",
        "initials": "PS",
        "city": "Zrenjanin",
        "club": "AK Begej",
        "bib": "3254",
        "category": "10K City Run",
        "category_slug": "10k",
        "role": "Runner",
        "pb": "0:41:58",
        "age_group": "M 20–24",
    },
    {
        "name": "Mina Tomić",
        "initials": "MT",
        "city": "Beograd",
        "club": "Terazije Running Club",
        "bib": "3377",
        "category": "10K City Run",
        "category_slug": "10k",
        "role": "Runner",
        "pb": "0:52:20",
        "age_group": "W 18–19",
    },
    {
        "name": "Vuk Šarić",
        "initials": "VŠ",
        "city": "Valjevo",
        "club": "Valjevo Run",
        "bib": "1129",
        "category": "Marathon",
        "category_slug": "marathon",
        "role": "Runner",
        "pb": "2:55:20",
        "age_group": "M 25–29",
    },
]


def render(request: Request, template_name: str, **context: Any) -> HTMLResponse:
    """Render a template with the shared context every page needs."""
    shared: dict[str, Any] = {
        "race_date_iso": RACE_DATE_ISO,
        "race_date_label": RACE_DATE_LABEL,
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
    return render(
        request,
        "index.html",
        page="home",
        runner_count=len(RUNNERS),
        club_count=len({runner["club"] for runner in RUNNERS}),
    )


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
    """Echo the submitted form back for preview only — nothing is stored."""
    raw = await request.form()
    form = {key: str(value) for key, value in raw.items()}
    category = next(
        (item for item in CATEGORIES if item["slug"] == form.get("category")),
        None,
    )
    form["category_label"] = category["name"] if category else "Race entry"
    return render(
        request,
        "register.html",
        page="register",
        selected_category=form.get("category", "marathon"),
        included=ENTRY_INCLUDES,
        submitted=True,
        form=form,
    )
