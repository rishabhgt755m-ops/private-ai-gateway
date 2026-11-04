"""Detect HTTP error bursts from sanitised events."""

from collections import deque


def detect_http_bursts(events: list[dict]) -> list[dict]:
    """Return burst summaries using 60-second sliding windows."""
    incidents = []

    for category, minimum in (("5xx", 3), ("4xx", 5)):
        relevant = sorted(
            (
                event["timestamp"]
                for event in events
                if event.get("category") == "http_error"
                and isinstance(event.get("timestamp"), (int, float))
                and type(event.get("status")) is int
                and (
                    500 <= event["status"] <= 599
                    if category == "5xx"
                    else 400 <= event["status"] <= 499
                )
            )
        )

        window = deque()

        for timestamp in relevant:
            window.append(timestamp)

            while window and timestamp - window[0] > 60:
                window.popleft()

            if len(window) >= minimum:
                incidents.append({
                    "category": f"http_{category}_burst",
                    "start": window[0],
                    "end": timestamp,
                    "count": len(window),
                })
                break

    return incidents


def detect_auth_failures(events: list[dict]) -> list[dict]:
    """Detect three or more auth-related responses within 60 seconds."""
    timestamps = sorted(
        event["timestamp"]
        for event in events
        if event.get("category") == "auth_failure"
        and type(event.get("timestamp")) in (int, float)
        and event.get("status") in (401, 403)
    )

    window = deque()

    for timestamp in timestamps:
        window.append(timestamp)

        while window and timestamp - window[0] > 60:
            window.popleft()

        if len(window) >= 3:
            return [{
                "category": "repeated_auth_failures",
                "start": window[0],
                "end": timestamp,
                "count": len(window),
            }]

    return []
