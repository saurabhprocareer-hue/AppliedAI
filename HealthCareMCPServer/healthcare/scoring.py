"""Pure scoring rules, kept free of database code so they are easy to test."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date

MAX_CHRONIC_POINTS = 3
MEDS_BEFORE_POLYPHARMACY = 2
MEDS_PER_POLYPHARMACY_POINT = 2


@dataclass(frozen=True)
class RiskScore:
    chronic_signal: int
    polypharmacy_signal: int
    abnormal_lab_signal: int

    @property
    def total(self) -> int:
        return self.chronic_signal + self.polypharmacy_signal + self.abnormal_lab_signal

    @property
    def tier(self) -> str:
        if self.total >= 5:
            return "HIGH"
        if self.total >= 3:
            return "MEDIUM"
        return "LOW"

    def as_dict(self) -> dict:
        return {**asdict(self), "total_signals": self.total}


def score_patient(chronic_conditions: int, active_meds: int, abnormal_labs: int) -> RiskScore:
    """One point per chronic condition (max 3), one per two meds above two, one per abnormal lab."""
    extra_meds = max(0, active_meds - MEDS_BEFORE_POLYPHARMACY)
    return RiskScore(
        chronic_signal=min(chronic_conditions, MAX_CHRONIC_POINTS),
        polypharmacy_signal=extra_meds // MEDS_PER_POLYPHARMACY_POINT,
        abnormal_lab_signal=abnormal_labs,
    )


def visits_within(visit_dates: list[date], days: int, as_of: date) -> int:
    return sum(1 for d in visit_dates if (as_of - d).days <= days)


def readmission_level(visits_90d: int, days_since_discharge: int | None, recurring: bool) -> str:
    recently_discharged = days_since_discharge is not None and days_since_discharge < 30
    if visits_90d >= 3 or (recently_discharged and recurring):
        return "HIGH"
    if visits_90d >= 2 or recurring:
        return "MODERATE"
    return "LOW"
