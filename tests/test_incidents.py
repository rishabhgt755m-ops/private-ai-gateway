"""Unit tests for HTTP incident detection."""

import unittest

from analyser.incidents import detect_http_bursts, detect_auth_failures


def event(timestamp, status):
    return {
        "timestamp": timestamp,
        "status": status,
        "category": "http_error",
    }


class TestHTTPBursts(unittest.TestCase):

    def test_5xx_burst_detected(self):
        events = [
            event(100, 500),
            event(110, 502),
            event(120, 503),
        ]
        result = detect_http_bursts(events)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["category"], "http_5xx_burst")
        self.assertEqual(result[0]["count"], 3)

    def test_4xx_burst_detected(self):
        events = [event(100 + i * 5, 404) for i in range(5)]
        result = detect_http_bursts(events)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["category"], "http_4xx_burst")
        self.assertEqual(result[0]["count"], 5)

    def test_isolated_errors_ignored(self):
        events = [
            event(100, 500),
            event(200, 502),
            event(300, 503),
        ]
        self.assertEqual(detect_http_bursts(events), [])

    def test_exact_60_second_boundary(self):
        events = [
            event(100, 500),
            event(130, 502),
            event(160, 503),
        ]
        result = detect_http_bursts(events)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["start"], 100)
        self.assertEqual(result[0]["end"], 160)

    def test_unsorted_events(self):
        events = [
            event(120, 503),
            event(100, 500),
            event(110, 502),
        ]
        result = detect_http_bursts(events)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["count"], 3)


if __name__ == "__main__":
    unittest.main()


class TestAuthFailureDetection(unittest.TestCase):

    def test_repeated_auth_failures_detected(self):
        events = [
            {"timestamp": 100, "status": 401, "category": "auth_failure"},
            {"timestamp": 110, "status": 403, "category": "auth_failure"},
            {"timestamp": 120, "status": 401, "category": "auth_failure"},
        ]

        result = detect_auth_failures(events)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["category"], "repeated_auth_failures")
        self.assertEqual(result[0]["count"], 3)

    def test_isolated_auth_failures_ignored(self):
        events = [
            {"timestamp": 100, "status": 401, "category": "auth_failure"},
            {"timestamp": 200, "status": 401, "category": "auth_failure"},
            {"timestamp": 300, "status": 403, "category": "auth_failure"},
        ]

        self.assertEqual(detect_auth_failures(events), [])

    def test_unsorted_auth_events(self):
        events = [
            {"timestamp": 120, "status": 401, "category": "auth_failure"},
            {"timestamp": 100, "status": 403, "category": "auth_failure"},
            {"timestamp": 110, "status": 401, "category": "auth_failure"},
        ]

        self.assertEqual(len(detect_auth_failures(events)), 1)

    def test_unrelated_events_ignored(self):
        events = [
            {"timestamp": 100, "status": 404, "category": "http_error"},
            {"timestamp": 110, "status": 500, "category": "http_error"},
            {"timestamp": 120, "status": 401, "category": "auth_failure"},
        ]

        self.assertEqual(detect_auth_failures(events), [])
