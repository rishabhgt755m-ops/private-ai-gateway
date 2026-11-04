"""Connect log parsing, incident detection, local inference and reporting."""

import json
from pathlib import Path

from analyser.parser import parse_http_event, parse_auth_failure
from analyser.incidents import detect_http_bursts, detect_auth_failures
from analyser.ollama_client import query_local_model, OllamaClientError
from analyser.report import write_report

MAX_LOG_LINES = 1000
MAX_LINE_CHARS = 8192


def analyse_logs(log_path: str, report_dir: str) -> dict:
    """Process a bounded local log file and generate an incident report."""

    http_events = []
    auth_events = []

    with Path(log_path).open("r", encoding="utf-8", errors="replace") as source:
        for index, line in enumerate(source):
            if index >= MAX_LOG_LINES:
                break

            if len(line) > MAX_LINE_CHARS:
                continue

            http_event = parse_http_event(line)
            if http_event:
                http_events.append(http_event)

            auth_event = parse_auth_failure(line)
            if auth_event:
                auth_events.append(auth_event)

    incidents = (
        detect_http_bursts(http_events)
        + detect_auth_failures(auth_events)
    )

    if not incidents:
        return {
            "status": "no_incidents",
            "incidents": 0,
            "report": None,
        }

    summary = json.dumps(incidents, separators=(",", ":"))

    try:
        analysis = query_local_model(summary)
        model_status = "success"
    except OllamaClientError:
        analysis = (
            "Local Ollama analysis unavailable. "
            "Review the observed incident evidence manually."
        )
        model_status = "unavailable"

    report_path = write_report(
        incidents=incidents,
        analysis=analysis,
        output_dir=report_dir,
    )

    return {
        "status": "report_created",
        "incidents": len(incidents),
        "model_status": model_status,
        "report": str(report_path),
    }
