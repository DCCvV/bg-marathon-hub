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

-- Podaci iz data/marathon.db
-- Beogradski maraton 2027

PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (1, 'Start · Bulevar kralja Aleksandra / Resavska', 0.0, 'Start', 'Talasi A–D · 08.00');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (2, 'Slavija', 2.5, 'Okrepna stanica', 'Voda · Hitna pomoć');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (3, 'Autokomanda', 5.0, 'Okrepna stanica', 'Voda · Toaleti');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (4, 'Ada Ciganlija', 10.5, 'Okrepna stanica', 'Voda · Gelovi');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (5, 'Novi Beograd · Bulevar Mihajla Pupina', 16.0, 'Okrepna stanica', 'Voda · Izotonik');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (6, 'Brankov most', 24.0, 'Okrepna stanica', 'Voda · Hitna pomoć');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (7, 'Dorćol · Kalemegdan', 30.5, 'Okrepna stanica', 'Voda · Gelovi');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (8, 'Slavija (drugi prolaz)', 37.0, 'Okrepna stanica', 'Voda · Kola');
INSERT INTO checkpoints (id, name, km_mark, checkpoint_type, notes) VALUES (9, 'Cilj · Terazije', 42.195, 'Cilj', 'Medalje · Garderoba');

INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (1, 'Milica Jovanović', 'milica.jovanovic@example.rs', 'Maraton', 'ŽAK Crvena zvezda', 'M', 1, 1, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (2, 'Nikola Petrović', 'nikola.petrovic@example.rs', 'Polumaraton', 'AK Vojvodina', 'L', 0, 2, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (3, 'Ana Marković', 'ana.markovic@example.rs', 'Trka zadovoljstva', 'Beogradski trkači', 'S', 1, 4, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (4, 'Stefan Ilić', 'stefan.ilic@example.rs', 'Maraton', 'AK Niš', 'L', 0, 3, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (5, 'Jovana Stanković', 'jovana.stankovic@example.rs', 'Polumaraton', 'AK Šumadija', 'M', 1, 5, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (6, 'Marko Đorđević', 'marko.djordjevic@example.rs', 'Maraton', 'BSK', 'XL', 0, 6, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (7, 'Sara Kovačević', 'sara.kovacevic@example.rs', 'Trka zadovoljstva', 'AK Spartak', 'S', 0, 7, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (8, 'Luka Nikolić', 'luka.nikolic@example.rs', 'Polumaraton', 'Pančevo trči', 'M', 1, 2, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (9, 'Ivana Radovanović', 'ivana.radovanovic@example.rs', 'Maraton', 'ŽAK Partizan', 'M', 0, 9, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (10, 'Petar Simić', 'petar.simic@example.rs', 'Trka zadovoljstva', 'AK Begej', 'L', 0, 1, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (11, 'Mina Tomić', 'mina.tomic@example.rs', 'Trka zadovoljstva', 'Terazijski trkački klub', 'S', 1, 3, '2026-12-04 23:10:26');
INSERT INTO runners (id, full_name, email, category, club, shirt_size, volunteer, checkpoint_id, created_at) VALUES (12, 'Vuk Šarić', 'vuk.saric@example.rs', 'Maraton', 'Valjevo trči', 'L', 0, 9, '2026-12-04 23:10:26');

COMMIT;
