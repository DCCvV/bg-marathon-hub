# Beogradski maraton — Marathon Hub

A small FastAPI + Jinja2 demo site for the Belgrade Marathon. Step 1 covers
three responsive pages with a shared header/footer, styled with CSS Grid and
Flexbox. There is no database, CRUD or server-side form validation yet.

## Pages

| Route       | Page                                                        |
| ----------- | ----------------------------------------------------------- |
| `/`         | Race overview, categories, course checkpoints, volunteers    |
| `/runners`  | Runner hub with client-side search/category filter           |
| `/register` | Demo registration form with entry fees and race information  |

## Project layout

```
app/
  __init__.py
  main.py            # FastAPI app instance + routes + in-memory demo data
templates/
  base.html          # Shared header/nav/footer
  index.html
  runners.html
  register.html
static/
  css/style.css      # Responsive layout (Grid + Flexbox)
  js/main.js         # Mobile nav, countdown, runner filter, fee helper
  favicon.svg
requirements.txt
```

## Run locally

From the project root:

```bash
.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Then open <http://127.0.0.1:8000>.

Without auto-reload:

```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Notes

- Registration is a preview only: the POST route echoes the submitted values
  back to the page and stores nothing.
- Race content (start at Bulevar kralja Aleksandra / Resavska, finish at
  Terazije, checkpoints, categories, volunteer roles) is realistic demo copy.
- Fonts are loaded from Google Fonts with system-font fallbacks.
