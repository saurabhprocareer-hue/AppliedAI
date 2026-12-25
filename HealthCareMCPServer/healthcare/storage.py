"""SQLite storage layer: connection handling and table definitions."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = Path(os.environ.get("HEALTHCARE_DB", PROJECT_ROOT / "data" / "patients.db"))

TABLES_DDL = """
CREATE TABLE IF NOT EXISTS patients (
    patient_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    age             INTEGER,
    gender          TEXT,
    blood_type      TEXT,
    contact_number  TEXT,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS visits (
    visit_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id        INTEGER REFERENCES patients(patient_id),
    visit_date        TEXT,
    discharge_date    TEXT,
    visit_type        TEXT,
    department        TEXT,
    attending_doctor  TEXT
);

CREATE TABLE IF NOT EXISTS diagnoses (
    diagnosis_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id      INTEGER REFERENCES patients(patient_id),
    visit_id        INTEGER REFERENCES visits(visit_id),
    diagnosis_code  TEXT,
    diagnosis_name  TEXT,
    diagnosis_type  TEXT CHECK (diagnosis_type IN ('acute', 'chronic')),
    diagnosed_date  TEXT
);

CREATE TABLE IF NOT EXISTS medications (
    medication_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id      INTEGER REFERENCES patients(patient_id),
    medication_name TEXT,
    dosage          TEXT,
    start_date      TEXT,
    end_date        TEXT,
    is_active       INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS lab_results (
    lab_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id       INTEGER REFERENCES patients(patient_id),
    visit_id         INTEGER REFERENCES visits(visit_id),
    test_name        TEXT,
    result_value     REAL,
    unit             TEXT,
    reference_range  TEXT,
    is_abnormal      INTEGER DEFAULT 0,
    test_date        TEXT
);
"""


@contextmanager
def open_db(read_only: bool = True) -> Iterator[sqlite3.Connection]:
    """Yield a connection whose rows behave like mappings.

    Read-only connections are opened with SQLite's ``mode=ro`` flag, so the
    engine itself refuses writes no matter what SQL is sent.
    """
    if read_only:
        if not DB_FILE.exists():
            raise FileNotFoundError(
                f"{DB_FILE} does not exist yet - run `python -m healthcare.seed` first."
            )
        conn = sqlite3.connect(f"{DB_FILE.as_uri()}?mode=ro", uri=True)
    else:
        DB_FILE.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(DB_FILE)

    conn.row_factory = sqlite3.Row
    try:
        yield conn
        if not read_only:
            conn.commit()
    finally:
        conn.close()


def ensure_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(TABLES_DDL)
