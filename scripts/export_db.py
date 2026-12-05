"""Izvoz SQLite baze u `db_export/` za predaju projekta.

Skripta cita `data/marathon.db` i pravi:
- `schema.sql` i `data.sql` (odvojeno),
- `marathon.sql` (sema + podaci),
- CSV i JSON izvoz za `checkpoints` i `runners`,
- kratak `README.md` sa pregledom izvoza.

Pokretanje iz korena projekta:

    .venv/bin/python scripts/export_db.py
"""

from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "marathon.db"
OUT_DIR = BASE_DIR / "db_export"
TABLES = ("checkpoints", "runners")


def sql_literal(value: Any) -> str:
    """Vraca vrednost kao SQL literal (NULL, broj ili bezbedan string)."""
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return repr(value)
    return "'" + str(value).replace("'", "''") + "'"


def read_table(
    conn: sqlite3.Connection, table: str
) -> tuple[list[str], list[dict[str, Any]]]:
    cursor = conn.execute(f"SELECT * FROM {table} ORDER BY id")
    columns = [column[0] for column in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return columns, rows


def read_schema(conn: sqlite3.Connection) -> str:
    rows = conn.execute(
        """
        SELECT sql
        FROM sqlite_master
        WHERE sql IS NOT NULL
          AND name NOT LIKE 'sqlite_%'
        ORDER BY CASE type WHEN 'table' THEN 0 ELSE 1 END, name
        """
    ).fetchall()
    statements = [row[0].strip().rstrip(";") + ";" for row in rows]
    return (
        "-- Šema baze: checkpoints i runners\n"
        "-- Beogradski maraton 2027\n\n"
        "PRAGMA foreign_keys = ON;\n\n"
        + "\n\n".join(statements)
        + "\n"
    )


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit(
            f"Baza nije pronađena: {DB_PATH}\n"
            "Pokreni aplikaciju jednom da bi se baza napravila."
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Baza se otvara samo za citanje, da izvoz ne menja originalne podatke.
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    try:
        schema_sql = read_schema(conn)
        (OUT_DIR / "schema.sql").write_text(schema_sql, encoding="utf-8")

        data_lines = [
            "-- Podaci iz data/marathon.db",
            "-- Beogradski maraton 2027",
            "",
            "PRAGMA foreign_keys = ON;",
            "BEGIN TRANSACTION;",
            "",
        ]
        counts: dict[str, int] = {}

        # Za svaku tabelu: SQL INSERT, CSV i JSON iz istog snimka baze.
        for table in TABLES:
            columns, rows = read_table(conn, table)
            counts[table] = len(rows)

            for row in rows:
                values = ", ".join(sql_literal(row[column]) for column in columns)
                data_lines.append(
                    f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({values});"
                )
            data_lines.append("")

            with (OUT_DIR / f"{table}.csv").open(
                "w", encoding="utf-8", newline=""
            ) as handle:
                writer = csv.DictWriter(handle, fieldnames=columns)
                writer.writeheader()
                writer.writerows(rows)

            (OUT_DIR / f"{table}.json").write_text(
                json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

        data_lines.append("COMMIT;")
        data_sql = "\n".join(data_lines) + "\n"
        (OUT_DIR / "data.sql").write_text(data_sql, encoding="utf-8")

        (OUT_DIR / "marathon.sql").write_text(
            schema_sql + "\n" + data_sql, encoding="utf-8"
        )

        readme = f"""# Izvoz baze — Beogradski maraton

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
| `checkpoints` | {counts["checkpoints"]} | `id` |
| `runners` | {counts["runners"]} | `checkpoint_id` → `checkpoints.id` |

## Ponovni izvoz

Iz korena projekta:

```bash
.venv/bin/python scripts/export_db.py
```

Skripta čita `data/marathon.db` i ponovo piše fajlove u `db_export/`.
"""
        (OUT_DIR / "README.md").write_text(readme, encoding="utf-8")
    finally:
        conn.close()

    print(f"Izvoz završen: {OUT_DIR}")
    for table in TABLES:
        print(f"  {table}: {counts[table]} redova")


if __name__ == "__main__":
    main()
