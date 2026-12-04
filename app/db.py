"""SQLite sloj za Beogradski maraton.

Dve tabele: checkpoints i runners. Svaka konekcija uključuje
PRAGMA foreign_keys = ON, a šeme i seed podaci su idempotentni.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "marathon.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS checkpoints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    km_mark REAL NOT NULL,
    checkpoint_type TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS runners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    club TEXT NOT NULL DEFAULT '',
    shirt_size TEXT NOT NULL DEFAULT '',
    volunteer INTEGER NOT NULL DEFAULT 0 CHECK (volunteer IN (0, 1)),
    checkpoint_id INTEGER REFERENCES checkpoints(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_runners_category ON runners(category);
CREATE INDEX IF NOT EXISTS idx_runners_checkpoint ON runners(checkpoint_id);
"""

SEED_CHECKPOINTS: list[tuple[str, float, str, str]] = [
    (
        "Start · Bulevar kralja Aleksandra / Resavska",
        0.0,
        "Start",
        "Talasi A–D · 08.00",
    ),
    ("Slavija", 2.5, "Okrepna stanica", "Voda · Hitna pomoć"),
    ("Autokomanda", 5.0, "Okrepna stanica", "Voda · Toaleti"),
    ("Ada Ciganlija", 10.5, "Okrepna stanica", "Voda · Gelovi"),
    (
        "Novi Beograd · Bulevar Mihajla Pupina",
        16.0,
        "Okrepna stanica",
        "Voda · Izotonik",
    ),
    ("Brankov most", 24.0, "Okrepna stanica", "Voda · Hitna pomoć"),
    ("Dorćol · Kalemegdan", 30.5, "Okrepna stanica", "Voda · Gelovi"),
    ("Slavija (drugi prolaz)", 37.0, "Okrepna stanica", "Voda · Kola"),
    ("Cilj · Terazije", 42.195, "Cilj", "Medalje · Garderoba"),
]

SEED_RUNNERS: list[tuple[str, str, str, str, str, int, str]] = [
    (
        "Milica Jovanović",
        "milica.jovanovic@example.rs",
        "Maraton",
        "ŽAK Crvena zvezda",
        "M",
        1,
        "Start · Bulevar kralja Aleksandra / Resavska",
    ),
    (
        "Nikola Petrović",
        "nikola.petrovic@example.rs",
        "Polumaraton",
        "AK Vojvodina",
        "L",
        0,
        "Slavija",
    ),
    (
        "Ana Marković",
        "ana.markovic@example.rs",
        "Trka zadovoljstva",
        "Beogradski trkači",
        "S",
        1,
        "Ada Ciganlija",
    ),
    (
        "Stefan Ilić",
        "stefan.ilic@example.rs",
        "Maraton",
        "AK Niš",
        "L",
        0,
        "Autokomanda",
    ),
    (
        "Jovana Stanković",
        "jovana.stankovic@example.rs",
        "Polumaraton",
        "AK Šumadija",
        "M",
        1,
        "Novi Beograd · Bulevar Mihajla Pupina",
    ),
    (
        "Marko Đorđević",
        "marko.djordjevic@example.rs",
        "Maraton",
        "BSK",
        "XL",
        0,
        "Brankov most",
    ),
    (
        "Sara Kovačević",
        "sara.kovacevic@example.rs",
        "Trka zadovoljstva",
        "AK Spartak",
        "S",
        0,
        "Dorćol · Kalemegdan",
    ),
    (
        "Luka Nikolić",
        "luka.nikolic@example.rs",
        "Polumaraton",
        "Pančevo trči",
        "M",
        1,
        "Slavija",
    ),
    (
        "Ivana Radovanović",
        "ivana.radovanovic@example.rs",
        "Maraton",
        "ŽAK Partizan",
        "M",
        0,
        "Cilj · Terazije",
    ),
    (
        "Petar Simić",
        "petar.simic@example.rs",
        "Trka zadovoljstva",
        "AK Begej",
        "L",
        0,
        "Start · Bulevar kralja Aleksandra / Resavska",
    ),
    (
        "Mina Tomić",
        "mina.tomic@example.rs",
        "Trka zadovoljstva",
        "Terazijski trkački klub",
        "S",
        1,
        "Autokomanda",
    ),
    (
        "Vuk Šarić",
        "vuk.saric@example.rs",
        "Maraton",
        "Valjevo trči",
        "L",
        0,
        "Cilj · Terazije",
    ),
]


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    """Otvara konekciju sa uključenim stranim ključevima."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Kreira šemu i seed podatke bez dupliranja pri ponovnom pokretanju."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with connection() as conn:
        conn.executescript(SCHEMA)

        for name, km_mark, checkpoint_type, notes in SEED_CHECKPOINTS:
            conn.execute(
                """
                INSERT INTO checkpoints (name, km_mark, checkpoint_type, notes)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    km_mark = excluded.km_mark,
                    checkpoint_type = excluded.checkpoint_type,
                    notes = excluded.notes
                """,
                (name, km_mark, checkpoint_type, notes),
            )

        has_runners = conn.execute("SELECT 1 FROM runners LIMIT 1").fetchone()
        if has_runners:
            return

        checkpoint_ids = {
            row["name"]: row["id"]
            for row in conn.execute("SELECT id, name FROM checkpoints")
        }
        for (
            full_name,
            email,
            category,
            club,
            shirt_size,
            volunteer,
            checkpoint_name,
        ) in SEED_RUNNERS:
            conn.execute(
                """
                INSERT INTO runners (
                    full_name, email, category, club, shirt_size,
                    volunteer, checkpoint_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    full_name,
                    email,
                    category,
                    club,
                    shirt_size,
                    volunteer,
                    checkpoint_ids.get(checkpoint_name),
                ),
            )


def list_checkpoints() -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            "SELECT id, name, km_mark, checkpoint_type, notes "
            "FROM checkpoints ORDER BY km_mark, id"
        ).fetchall()
    return [dict(row) for row in rows]


def get_checkpoint(checkpoint_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            "SELECT id, name, km_mark, checkpoint_type, notes "
            "FROM checkpoints WHERE id = ?",
            (checkpoint_id,),
        ).fetchone()
    return dict(row) if row else None


def list_runners(query: str = "", category: str = "") -> list[dict[str, Any]]:
    sql = """
        SELECT r.id, r.full_name, r.email, r.category, r.club,
               r.shirt_size, r.volunteer, r.checkpoint_id, r.created_at,
               c.name AS checkpoint_name, c.km_mark AS checkpoint_km,
               c.checkpoint_type AS checkpoint_type
        FROM runners r
        LEFT JOIN checkpoints c ON c.id = r.checkpoint_id
        WHERE 1 = 1
    """
    params: list[Any] = []

    if query:
        like = f"%{query}%"
        sql += (
            " AND (r.full_name LIKE ? OR r.club LIKE ? "
            "OR r.email LIKE ? OR c.name LIKE ?)"
        )
        params.extend([like, like, like, like])

    if category:
        sql += " AND r.category = ?"
        params.append(category)

    sql += " ORDER BY r.created_at DESC, r.id DESC"
    with connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def get_runner(runner_id: int) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute(
            """
            SELECT r.id, r.full_name, r.email, r.category, r.club,
                   r.shirt_size, r.volunteer, r.checkpoint_id, r.created_at,
                   c.name AS checkpoint_name, c.km_mark AS checkpoint_km,
                   c.checkpoint_type AS checkpoint_type
            FROM runners r
            LEFT JOIN checkpoints c ON c.id = r.checkpoint_id
            WHERE r.id = ?
            """,
            (runner_id,),
        ).fetchone()
    return dict(row) if row else None


def create_runner(data: dict[str, Any]) -> int:
    with connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO runners (
                full_name, email, category, club, shirt_size,
                volunteer, checkpoint_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["full_name"],
                data["email"],
                data["category"],
                data["club"],
                data["shirt_size"],
                data["volunteer"],
                data["checkpoint_id"],
            ),
        )
        return int(cursor.lastrowid)


def update_runner(runner_id: int, data: dict[str, Any]) -> int:
    with connection() as conn:
        cursor = conn.execute(
            """
            UPDATE runners SET
                full_name = ?, email = ?, category = ?, club = ?,
                shirt_size = ?, volunteer = ?, checkpoint_id = ?
            WHERE id = ?
            """,
            (
                data["full_name"],
                data["email"],
                data["category"],
                data["club"],
                data["shirt_size"],
                data["volunteer"],
                data["checkpoint_id"],
                runner_id,
            ),
        )
        return int(cursor.rowcount)


def delete_runner(runner_id: int) -> int:
    with connection() as conn:
        cursor = conn.execute("DELETE FROM runners WHERE id = ?", (runner_id,))
        return int(cursor.rowcount)


def get_stats() -> dict[str, int]:
    with connection() as conn:
        runner_row = conn.execute(
            "SELECT COUNT(*) AS total, "
            "COALESCE(SUM(volunteer), 0) AS volunteers FROM runners"
        ).fetchone()
        checkpoint_count = conn.execute(
            "SELECT COUNT(*) FROM checkpoints"
        ).fetchone()[0]
    return {
        "total": int(runner_row["total"]),
        "volunteers": int(runner_row["volunteers"]),
        "checkpoints": int(checkpoint_count),
    }
