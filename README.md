# Beogradski maraton — trkački hub

Mali probni sajt Beogradskog maratona napravljen uz FastAPI i Jinja2. Tri
stranice dele zajedničku navigaciju i podnožje, a raspored je građen CSS
Grid i Flexbox tehnikama. Nema baze, CRUD-a ni pune validacije forme.

## Stranice

| Ruta        | Sadržaj                                                         |
| ----------- | --------------------------------------------------------------- |
| `/`         | Trka, kategorije, staza i okrepne stanice, volonterske uloge     |
| `/runners`  | Startna lista sa pretragom i filterom po kategoriji              |
| `/register` | Probna prijava sa kotizacijama i informacijama o startnom paketu  |

## Struktura projekta

```
app/
  __init__.py
  main.py            # FastAPI aplikacija, rute i podaci u memoriji
templates/
  base.html          # Zajedničko zaglavlje, navigacija i podnožje
  index.html
  runners.html
  register.html
static/
  css/style.css      # Responzivni raspored (Grid + Flexbox)
  js/main.js         # Mobilni meni, filter trkača, kotizacija
  favicon.svg
requirements.txt
```

## Pokretanje

Iz korena projekta:

```bash
.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Zatim otvori <http://127.0.0.1:8000>.

Bez automatskog osvežavanja:

```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Napomene

- Prijava je samo probna: POST ruta prikazuje unete podatke i ništa ne čuva.
- Sadržaj trke (start na Bulevaru kralja Aleksandra / Resavska, cilj na
  Terazijama, okrepne stanice, kategorije i volonterske uloge) je realističan
  probni materijal.
- Interfejs koristi sistemske fontove, bez spoljnih zavisnosti.
