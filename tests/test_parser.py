"""Unit tests for the HTTP log parser."""

import json
import unittest

from analyser.parser import parse_http_event


class TestHTTPParser(unittest.TestCase):

    def test_http_404(self):
        line = '{"ts": 1793820000, "status": 404}'
        result = parse_http_event(line)

        self.assertEqual(result["status"], 404)
        self.assertEqual(result["category"], "http_error")

    def test_http_500(self):
        line = '{"ts": 1793820000, "status": 500}'
        result = parse_http_event(line)

        self.assertEqual(result["status"], 500)

    def test_successful_request_ignored(self):
        line = '{"ts": 1793820000, "status": 200}'
        self.assertIsNone(parse_http_event(line))

    def test_malformed_json_ignored(self):
        self.assertIsNone(parse_http_event("{invalid json"))

    def test_sensitive_fields_excluded(self):
        line = json.dumps({
            "ts": 1793820000,
            "status": 401,
            "request": {
                "uri": "/private?token=SECRET_VALUE",
                "headers": {
                    "Authorization": ["Bearer SECRET_VALUE"],
                    "Cookie": ["session=SECRET_VALUE"]
                }
            }
        })

        result = parse_http_event(line)

        self.assertEqual(
            set(result.keys()),
            {"timestamp", "status", "category"}
        )
        self.assertNotIn("SECRET_VALUE", json.dumps(result))


if __name__ == "__main__":
    unittest.main()


class TestAuthFailureParser(unittest.TestCase):

    def test_401_detected(self):
        from analyser.parser import parse_auth_failure

        line = '{"ts": 100, "status": 401}'
        result = parse_auth_failure(line)

        self.assertEqual(result["category"], "auth_failure")
        self.assertEqual(result["status"], 401)

    def test_403_detected(self):
        from analyser.parser import parse_auth_failure

        line = '{"ts": 100, "status": 403}'
        result = parse_auth_failure(line)

        self.assertEqual(result["status"], 403)

    def test_other_status_ignored(self):
        from analyser.parser import parse_auth_failure

        for status in (200, 302, 404, 500):
            line = json.dumps({"ts": 100, "status": status})
            self.assertIsNone(parse_auth_failure(line))

    def test_auth_credentials_excluded(self):
        from analyser.parser import parse_auth_failure

        line = json.dumps({
            "ts": 100,
            "status": 401,
            "request": {
                "headers": {
                    "Authorization": ["Bearer SECRET_TOKEN"]
                }
            }
        })

        result = parse_auth_failure(line)

        self.assertEqual(
            set(result),
            {"timestamp", "status", "category"}
        )
        self.assertNotIn("SECRET_TOKEN", json.dumps(result))
