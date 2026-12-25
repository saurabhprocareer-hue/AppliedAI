"""Queries that back the MCP tools."""

from __future__ import annotations

import re
import sqlite3
from datetime import date

from . import scoring
from .storage import DB_FILE, open_db

_READ_ONLY_START = re.compile(r"^\s*(SELECT|WITH)\b", re.IGNORECASE)


class PatientNotFound(LookupError):
    pass


def _patient_row(conn: sqlite3.Connection, patient_id: int) -> sqlite3.Row:
    row = conn.execute(
        "SELECT patient_id, name, age, gender, blood_type FROM patients WHERE patient_id = ?",
        (patient_id,),
    ).fetchone()
    if row is None:
        raise PatientNotFound(f"No patient has ID {patient_id}.")
    return row


def _latest_labs(conn: sqlite3.Connection, patient_id: int) -> list[dict]:
    rows = conn.execute(
        """SELECT test_name, result_value, unit, reference_range, is_abnormal, test_date
           FROM lab_results WHERE patient_id = ? ORDER BY test_date DESC""",
        (patient_id,),
    ).fetchall()
    latest: dict[str, dict] = {}
    for r in rows:
        latest.setdefault(r["test_name"], dict(r))
    return list(latest.values())


def risk_profile(patient_id: int) -> dict:
    with open_db() as conn:
        try:
            patient = _patient_row(conn, patient_id)
        except PatientNotFound as exc:
            return {"error": str(exc)}

        chronic = conn.execute(
            """SELECT COUNT(DISTINCT diagnosis_name) FROM diagnoses
               WHERE patient_id = ? AND diagnosis_type = 'chronic'""",
            (patient_id,),
        ).fetchone()[0]
        meds = conn.execute(
            "SELECT COUNT(*) FROM medications WHERE patient_id = ? AND is_active = 1",
            (patient_id,),
        ).fetchone()[0]
        flagged = [lab for lab in _latest_labs(conn, patient_id) if lab["is_abnormal"]]

    score = scoring.score_patient(chronic, meds, len(flagged))
    return {
        "patient": dict(patient),
        "risk_factors": {
            "chronic_condition_count": chronic,
            "active_medication_count": meds,
            "abnormal_lab_count": len(flagged),
            "abnormal_labs": flagged,
        },
        "scoring": score.as_dict(),
        "risk_tier": score.tier,
    }


def readmission_report(patient_id: int, as_of: date | None = None) -> dict:
    as_of = as_of or date.today()
    with open_db() as conn:
        try:
            name = _patient_row(conn, patient_id)["name"]
        except PatientNotFound as exc:
            return {"error": str(exc)}

        visits = conn.execute(
            """SELECT visit_date, discharge_date FROM visits
               WHERE patient_id = ? ORDER BY visit_date DESC""",
            (patient_id,),
        ).fetchall()
        recurring = [
            dict(r)
            for r in conn.execute(
                """SELECT diagnosis_name, COUNT(DISTINCT visit_id) AS visit_count
                   FROM diagnoses WHERE patient_id = ?
                   GROUP BY diagnosis_name HAVING visit_count >= 2""",
                (patient_id,),
            )
        ]

    visit_dates = [date.fromisoformat(v["visit_date"]) for v in visits]
    counts = {f"last_{n}_days": scoring.visits_within(visit_dates, n, as_of) for n in (30, 90, 180)}

    last_discharge = None
    if visits and visits[0]["discharge_date"]:
        last_discharge = date.fromisoformat(visits[0]["discharge_date"])
    days_out = (as_of - last_discharge).days if last_discharge else None

    level = scoring.readmission_level(counts["last_90_days"], days_out, bool(recurring))
    return {
        "patient_id": patient_id,
        "patient_name": name,
        "as_of": as_of.isoformat(),
        "visit_counts": counts,
        "days_since_last_discharge": days_out,
        "last_discharge_date": last_discharge.isoformat() if last_discharge else None,
        "has_recurring_diagnoses": bool(recurring),
        "recurring_diagnoses": recurring,
        "readmission_risk": level,
        "summary": _readmission_summary(name, level, counts, days_out, recurring),
    }


def _readmission_summary(name, level, counts, days_out, recurring) -> str:
    conditions = ", ".join(r["diagnosis_name"] for r in recurring[:2])
    if level == "HIGH":
        parts = [f"{counts['last_90_days']} visit(s) in the last 90 days"]
        if days_out is not None:
            parts.append(f"last discharged {days_out} day(s) ago")
        if recurring:
            parts.append(f"{len(recurring)} recurring condition(s)")
        return f"High readmission risk for {name}: " + "; ".join(parts) + "."
    if level == "MODERATE":
        detail = f"; recurring: {conditions}" if recurring else ""
        return f"Moderate readmission risk for {name}: {counts['last_90_days']} visit(s) in the last 90 days{detail}."
    return f"Low readmission risk for {name}: {counts['last_180_days']} visit(s) in the last 180 days."


def describe_schema() -> dict:
    with open_db() as conn:
        names = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        tables = {}
        for name in names:
            columns = [
                {
                    "column": c["name"],
                    "type": c["type"],
                    "not_null": bool(c["notnull"]),
                    "primary_key": bool(c["pk"]),
                    "default": c["dflt_value"],
                }
                for c in conn.execute(f'PRAGMA table_info("{name}")')
            ]
            rows = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
            tables[name] = {"columns": columns, "row_count": rows}

    return {"database": DB_FILE.name, "table_count": len(tables), "tables": tables}


def validate_read_only(sql: str) -> str | None:
    """Return an error message if ``sql`` is not a single SELECT/WITH statement."""
    if not _READ_ONLY_START.match(sql):
        return "Only SELECT (or WITH ... SELECT) queries are allowed."
    if ";" in sql.strip().rstrip(";"):
        return "Send one statement at a time."
    return None


def run_select(sql: str, max_rows: int = 50) -> dict:
    base = {"sql": sql, "results": [], "row_count": 0}
    problem = validate_read_only(sql)
    if problem:
        return {**base, "status": "error", "error": problem}

    try:
        with open_db() as conn:  # read-only connection: writes fail at the engine level too
            rows = [dict(r) for r in conn.execute(sql).fetchmany(max(1, max_rows))]
    except sqlite3.Error as exc:
        return {**base, "status": "error", "error": str(exc)}

    return {**base, "status": "success", "results": rows, "row_count": len(rows)}
