"""Integration tests for the incident analysis pipeline."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from analyser.pipeline import analyse_logs
from analyser.ollama_client import OllamaClientError


class TestAnalysisPipeline(unittest.TestCase):

    def write_logs(self, directory, statuses):
        path = Path(directory) / "synthetic.jsonl"

        with path.open("w", encoding="utf-8") as file:
            for index, status in enumerate(statuses):
                file.write(json.dumps({
                    "ts": 100 + index * 10,
                    "status": status,
                    "request": {
                        "headers": {
                            "Authorization": ["Bearer SYNTHETIC_SECRET"]
                        }
                    }
                }) + "\n")

        return path

    @patch("analyser.pipeline.query_local_model")
    def test_incident_creates_report(self, mock_model):
        mock_model.return_value = "Possible service overload; unverified."

        with tempfile.TemporaryDirectory() as directory:
            logs = self.write_logs(directory, [500, 502, 503])
            reports = Path(directory) / "reports"

            result = analyse_logs(str(logs), str(reports))

            self.assertEqual(result["status"], "report_created")
            self.assertEqual(result["incidents"], 1)
            self.assertEqual(result["model_status"], "success")

            report = Path(result["report"]).read_text()

            self.assertIn("http_5xx_burst", report)
            self.assertIn("unverified", report)
            self.assertNotIn("SYNTHETIC_SECRET", report)

            mock_model.assert_called_once()

    @patch("analyser.pipeline.query_local_model")
    def test_no_incidents_skips_model(self, mock_model):
        with tempfile.TemporaryDirectory() as directory:
            logs = self.write_logs(directory, [200, 302, 404])

            result = analyse_logs(
                str(logs),
                str(Path(directory) / "reports"),
            )

            self.assertEqual(result["status"], "no_incidents")
            self.assertIsNone(result["report"])
            mock_model.assert_not_called()

    @patch("analyser.pipeline.query_local_model")
    def test_ollama_failure_preserves_report(self, mock_model):
        mock_model.side_effect = OllamaClientError("Unavailable")

        with tempfile.TemporaryDirectory() as directory:
            logs = self.write_logs(directory, [500, 502, 503])

            result = analyse_logs(
                str(logs),
                str(Path(directory) / "reports"),
            )

            self.assertEqual(result["status"], "report_created")
            self.assertEqual(result["model_status"], "unavailable")

            report = Path(result["report"]).read_text()

            self.assertIn("Local Ollama analysis unavailable", report)
            self.assertIn("http_5xx_burst", report)


if __name__ == "__main__":
    unittest.main()


class TestMalformedLogInput(unittest.TestCase):

    def test_invalid_utf8_is_handled(self):
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "invalid.jsonl"
            log_path.write_bytes(b"\xff\xfe\xfd\n")

            result = analyse_logs(
                str(log_path),
                str(Path(directory) / "reports"),
            )

            self.assertEqual(result["status"], "no_incidents")
            self.assertIsNone(result["report"])


class TestMissingLogFile(unittest.TestCase):

    def test_missing_file_raises_file_not_found(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.jsonl"

            with self.assertRaises(FileNotFoundError):
                analyse_logs(
                    str(missing),
                    str(Path(directory) / "reports"),
                )

            self.assertFalse((Path(directory) / "reports").exists())


class TestBoundedLogIngestion(unittest.TestCase):

    @patch("analyser.pipeline.query_local_model")
    def test_log_line_limit_enforced(self, mock_model):
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "large.jsonl"

            with log_path.open("w", encoding="utf-8") as file:
                for index in range(1000):
                    file.write(json.dumps({
                        "ts": 100 + index,
                        "status": 200,
                    }) + "\n")

                for index in range(3):
                    file.write(json.dumps({
                        "ts": 2000 + index,
                        "status": 500,
                    }) + "\n")

            result = analyse_logs(
                str(log_path),
                str(Path(directory) / "reports"),
            )

            self.assertEqual(result["status"], "no_incidents")
            mock_model.assert_not_called()


class TestOversizedLogLine(unittest.TestCase):

    @patch("analyser.pipeline.query_local_model")
    def test_oversized_line_ignored(self, mock_model):
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "oversized.jsonl"

            with log_path.open("w", encoding="utf-8") as file:
                for index in range(3):
                    file.write(json.dumps({
                        "ts": 100 + index * 10,
                        "status": 500,
                        "padding": "X" * 9000,
                    }) + "\n")

            result = analyse_logs(
                str(log_path),
                str(Path(directory) / "reports"),
            )

            self.assertEqual(result["status"], "no_incidents")
            mock_model.assert_not_called()
