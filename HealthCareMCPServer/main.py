"""Entry point: exposes the patient-records tools over MCP Streamable HTTP.

    python main.py            # serves http://127.0.0.1:8000/mcp
    HOST / PORT env vars override the bind address.
"""

from __future__ import annotations

import os
from datetime import date
from typing import Optional

import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.middleware.cors import CORSMiddleware

from healthcare import records

server = FastMCP(name="healthcare-records")


@server.tool()
def patient_risk_summary(patient_id: int) -> dict:
    """Score a patient's overall clinical risk as LOW, MEDIUM or HIGH.

    Combines chronic diagnoses, number of active medications and the latest
    abnormal lab values, and returns the breakdown along with the tier.
    """
    return records.risk_profile(patient_id)


@server.tool()
def readmission_insights(patient_id: int, as_of_date: Optional[str] = None) -> dict:
    """Estimate how likely a patient is to be readmitted (LOW, MODERATE or HIGH).

    Looks at visits in the last 30/90/180 days, time since last discharge and
    diagnoses that keep coming back. `as_of_date` (YYYY-MM-DD) sets the
    reference day; it defaults to today.
    """
    as_of = date.fromisoformat(as_of_date) if as_of_date else None
    return records.readmission_report(patient_id, as_of)


@server.tool()
def database_schema() -> dict:
    """List every table in the patient database with its columns, types and row count.

    Call this before writing SQL for `query_database`.
    """
    return records.describe_schema()


@server.tool()
def query_database(sql_query: str, max_rows: int = 50) -> dict:
    """Run a single read-only SELECT (or WITH ... SELECT) against the patient database.

    Anything that would modify data is rejected. At most `max_rows` rows are returned.
    """
    return records.run_select(sql_query, max_rows)


def build_app():
    app = server.streamable_http_app()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["mcp-session-id"],
    )
    return app


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    print(f"healthcare-records MCP server -> http://{host}:{port}/mcp")
    uvicorn.run(build_app(), host=host, port=port)
