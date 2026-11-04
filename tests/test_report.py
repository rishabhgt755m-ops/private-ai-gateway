"""Unit tests for private incident reporting."""

import tempfile
import unittest
from pathlib import Path

from analyser.report import write_report


class TestIncidentReport(unittest.TestCase):

    def test_report_created_with_evidence(self):
        incidents = [{
            "category": "http_5xx_burst",
            "count": 3,
            "start": 100,
            "end": 120,
        }]

        with tempfile.TemporaryDirectory() as directory:
            report = write_report(
                incidents,
                "Possible overload; root cause unverified.",
                directory,
            )

            self.assertTrue(report.exists())

            content = report.read_text(encoding="utf-8")

            self.assertIn("http_5xx_burst", content)
            self.assertIn("3 events", content)
            self.assertIn("unverified hypotheses", content)
            self.assertIn("root cause unverified", content)

            self.assertEqual(report.stat().st_mode & 0o777, 0o600)

    def test_empty_incidents_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                write_report([], "Analysis", directory)

    def test_empty_analysis_rejected(self):
        incidents = [{
            "category": "http_5xx_burst",
            "count": 3,
            "start": 100,
            "end": 120,
        }]

        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                write_report(incidents, " ", directory)


if __name__ == "__main__":
    unittest.main()


class TestIncidentDuration(unittest.TestCase):

    def test_duration_calculated_by_python(self):
        incidents = [{
            "category": "http_5xx_burst",
            "count": 3,
            "start": 100,
            "end": 120,
        }]

        with tempfile.TemporaryDirectory() as directory:
            report = write_report(
                incidents,
                "Possible overload; unverified.",
                directory,
            )

            content = report.read_text(encoding="utf-8")

            self.assertIn(
                "observed interval: 20 seconds",
                content,
            )
