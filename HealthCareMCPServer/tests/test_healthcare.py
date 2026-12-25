import os
import tempfile
import unittest
from datetime import date
from pathlib import Path

os.environ["HEALTHCARE_DB"] = str(Path(tempfile.mkdtemp()) / "test.db")

from healthcare import records, scoring, seed  # noqa: E402


class ScoringRules(unittest.TestCase):
    def test_chronic_points_are_capped(self):
        self.assertEqual(scoring.score_patient(7, 0, 0).chronic_signal, 3)

    def test_polypharmacy_points(self):
        self.assertEqual(scoring.score_patient(0, 2, 0).polypharmacy_signal, 0)
        self.assertEqual(scoring.score_patient(0, 5, 0).polypharmacy_signal, 1)
        self.assertEqual(scoring.score_patient(0, 6, 0).polypharmacy_signal, 2)

    def test_tiers(self):
        self.assertEqual(scoring.score_patient(1, 2, 1).tier, "LOW")
        self.assertEqual(scoring.score_patient(2, 2, 1).tier, "MEDIUM")
        self.assertEqual(scoring.score_patient(3, 4, 1).tier, "HIGH")

    def test_readmission_levels(self):
        self.assertEqual(scoring.readmission_level(3, None, False), "HIGH")
        self.assertEqual(scoring.readmission_level(0, 10, True), "HIGH")
        self.assertEqual(scoring.readmission_level(0, 90, True), "MODERATE")
        self.assertEqual(scoring.readmission_level(1, 5, False), "LOW")


class AgainstSeededDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        seed.rebuild()

    def test_known_tiers(self):
        self.assertEqual(records.risk_profile(4)["risk_tier"], "HIGH")
        self.assertEqual(records.risk_profile(8)["risk_tier"], "LOW")

    def test_unknown_patient(self):
        self.assertIn("error", records.risk_profile(999))

    def test_readmission_as_of_date(self):
        report = records.readmission_report(4, as_of=date(2024, 12, 15))
        self.assertEqual(report["days_since_last_discharge"], 10)
        self.assertEqual(report["readmission_risk"], "HIGH")

    def test_select_is_allowed(self):
        result = records.run_select("SELECT name FROM patients ORDER BY patient_id", max_rows=2)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["row_count"], 2)

    def test_writes_are_rejected(self):
        for sql in (
            "DELETE FROM patients",
            "SELECT 1; DROP TABLE patients",
            "WITH x AS (SELECT 1) DELETE FROM patients",
        ):
            self.assertEqual(records.run_select(sql)["status"], "error", sql)
        self.assertEqual(records.run_select("SELECT COUNT(*) AS n FROM patients")["results"][0]["n"], 10)


if __name__ == "__main__":
    unittest.main()
