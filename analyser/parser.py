"""Parse allowlisted fields from structured platform logs."""

import json


def parse_http_event(line: str) -> dict | None:
    """Return a minimal HTTP error event, or None."""
    try:
        record = json.loads(line)
    except (json.JSONDecodeError, TypeError):
        return None

    if not isinstance(record, dict):
        return None

    status = record.get("status")
    timestamp = record.get("ts")

    if type(status) is not int or not 400 <= status <= 599:
        return None

    if type(timestamp) not in (int, float):
        return None

    return {
        "timestamp": timestamp,
        "status": status,
        "category": "http_error",
    }


def parse_auth_failure(line: str) -> dict | None:
    """Extract a minimal authentication-related HTTP event."""
    event = parse_http_event(line)

    if event is None:
        return None

    if event["status"] not in (401, 403):
        return None

    return {
        "timestamp": event["timestamp"],
        "status": event["status"],
        "category": "auth_failure",
    }
