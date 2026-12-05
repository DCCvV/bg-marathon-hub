-- Šema baze: checkpoints i runners
-- Beogradski maraton 2027

PRAGMA foreign_keys = ON;

CREATE TABLE checkpoints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    km_mark REAL NOT NULL,
    checkpoint_type TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE runners (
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

CREATE INDEX idx_runners_category ON runners(category);

CREATE INDEX idx_runners_checkpoint ON runners(checkpoint_id);
