"""Rebuild the demo database from ``sample_data``.

Usage:  python -m healthcare.seed
"""

from __future__ import annotations

import sqlite3

from .sample_data import PATIENTS, Patient
from .storage import DB_FILE, ensure_tables, open_db

TABLES = ("lab_results", "medications", "diagnoses", "visits", "patients")


def _insert(conn: sqlite3.Connection, table: str, **values) -> int:
    cols = ", ".join(values)
    marks = ", ".join("?" * len(values))
    cur = conn.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", tuple(values.values()))
    return cur.lastrowid


def _load_patient(conn: sqlite3.Connection, p: Patient) -> None:
    pid = _insert(conn, "patients", name=p.name, age=p.age, gender=p.gender,
                  blood_type=p.blood_type, contact_number=p.phone)

    for v in p.visits:
        vid = _insert(conn, "visits", patient_id=pid, visit_date=v.admitted,
                      discharge_date=v.discharged, visit_type=v.kind,
                      department=v.department, attending_doctor=v.doctor)
        for dx in v.diagnoses:
            _insert(conn, "diagnoses", patient_id=pid, visit_id=vid, diagnosis_code=dx.code,
                    diagnosis_name=dx.name, diagnosis_type=dx.kind, diagnosed_date=v.admitted)
        for lab in v.labs:
            _insert(conn, "lab_results", patient_id=pid, visit_id=vid, test_name=lab.test,
                    result_value=lab.value, unit=lab.unit, reference_range=lab.normal_range,
                    is_abnormal=int(lab.flagged), test_date=v.admitted)

    for rx in p.meds:
        _insert(conn, "medications", patient_id=pid, medication_name=rx.drug, dosage=rx.dose,
                start_date=rx.started, end_date=rx.stopped, is_active=int(rx.stopped is None))


def rebuild() -> dict[str, int]:
    with open_db(read_only=False) as conn:
        ensure_tables(conn)
        for table in TABLES:
            conn.execute(f"DELETE FROM {table}")
        conn.execute("DELETE FROM sqlite_sequence")
        for patient in PATIENTS:
            _load_patient(conn, patient)
        return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in reversed(TABLES)}


if __name__ == "__main__":
    counts = rebuild()
    print(f"Seeded {DB_FILE}")
    for table, n in counts.items():
        print(f"  {table:<12} {n}")
