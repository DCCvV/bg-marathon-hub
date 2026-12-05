# Izvoz baze — Beogradski maraton

Izvoz SQLite baze `data/marathon.db` za predaju projekta. Baza je relacijska:
`runners.checkpoint_id` je strani ključ na `checkpoints.id`
(`ON DELETE SET NULL`).

## Sadržaj

| Fajl | Opis |
| --- | --- |
| `schema.sql` | Šema tabela `checkpoints` i `runners`, indeksi i `PRAGMA foreign_keys`. |
| `data.sql` | `INSERT` naredbe za sve zapise iz baze. |
| `marathon.sql` | Šema i podaci u jednoj datoteci. |
| `checkpoints.csv` / `checkpoints.json` | Okrepne stanice i start/cilj. |
| `runners.csv` / `runners.json` | Prijave trkača sa vezom na stanicu. |

## Tabele

| Tabela | Redova | Veza |
| --- | ---: | --- |
| `checkpoints` | 9 | `id` |
| `runners` | 12 | `checkpoint_id` → `checkpoints.id` |

## Ponovni izvoz

Iz korena projekta:

```bash
.venv/bin/python scripts/export_db.py
```

Skripta čita `data/marathon.db` i ponovo piše fajlove u `db_export/`.
