# Beogradski maraton — trkački hub

Mali probni sajt Beogradskog maratona napravljen uz FastAPI, Jinja2 i SQLite.
Tri stranice dele zajedničku navigaciju i podnožje, a raspored je građen CSS
Grid i Flexbox tehnikama. Podrazumevana je tamna tema sa čistom crnom
pozadinom, oštrim ivicama i prekidačem za svetlu temu koji pamti izbor u
`localStorage`.

## Stranice

| Ruta        | Sadržaj                                                          |
| ----------- | ---------------------------------------------------------------- |
| `/`         | Trka, kategorije, okrepne stanice iz baze, volonterske uloge      |
| `/runners`  | Startna lista iz baze: pretraga, filter, izmena i brisanje zapisa |
| `/register` | Prijava koja se upisuje u bazu, uz izbor okrepne stanice          |

## Baza

SQLite baza se pravi automatski pri pokretanju u `data/marathon.db`.

- `checkpoints` — okrepne stanice i start/cilj (`name`, `km_mark`,
  `checkpoint_type`, `notes`).
- `runners` — prijave trkača (`full_name`, `email`, `category`, `club`,
  `shirt_size`, `volunteer`, `checkpoint_id`, `created_at`).

`runners.checkpoint_id` je strani ključ na `checkpoints.id`, a svaka konekcija
uključuje `PRAGMA foreign_keys = ON`. Kreiranje šeme i početni podaci su
idempotentni, pa ponovno pokretanje ne duplira zapise.

## CRUD

- **Create** — `/register` upisuje novog trkača.
- **Read** — `/runners` čita zapise uz pretragu (`q`) i filter kategorije.
- **Update** — `/runners?edit=ID` otvara formu, a
  `POST /runners/ID/update` čuva izmene.
- **Delete** — `POST /runners/ID/delete` briše zapis iz baze.

Sve SQL naredbe koriste parametrizovane upite.

## Validacija

Forme za prijavu i izmenu koriste `novalidate` i sopstvenu validaciju u
`static/js/main.js`, sa porukama na srpskom i bez native browser popup-a.
Server i SQLite i dalje proveravaju obavezna polja, imejl, strani ključ i
jedinstvenost imejl adrese.

## Izvoz baze

Relacijski izvoz za predaju nalazi se u `db_export/`: šema, SQL podaci, CSV i
JSON za tabele `checkpoints` i `runners`. Ponovni izvoz:

```bash
.venv/bin/python scripts/export_db.py
```

## Struktura projekta

```
app/
  __init__.py
  main.py            # FastAPI aplikacija i rute
  db.py              # SQLite šema, seed i CRUD funkcije
templates/
  base.html          # Zajedničko zaglavlje, navigacija, tema i podnožje
  index.html
  runners.html
  register.html
static/
  css/style.css      # Tamna/svetla TUI tema, Grid + Flexbox
  js/main.js         # Tema, meni, validacija, potvrda brisanja, kotizacija
  favicon.svg
scripts/
  export_db.py       # Izvoz baze u db_export/
db_export/           # SQL, CSV i JSON izvoz za predaju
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

- Prijava je probna: plaćanje nije deo projekta, ali se podaci čuvaju u SQLite
  bazi.
- Sadržaj trke (start na Bulevaru kralja Aleksandra / Resavska, cilj na
  Terazijama, okrepne stanice, kategorije i volonterske uloge) je realističan
  probni materijal.
- Interfejs koristi sistemske fontove i monospace za podatke, bez spoljnih
  zavisnosti. Sve ivice su oštre (0px radijus), a kategorije i statusi imaju
  različite akcentne boje.
- `data/` je u `.gitignore` jer je baza lokalna.
