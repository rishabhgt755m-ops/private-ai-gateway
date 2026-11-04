"""Generate private Markdown incident reports."""

from datetime import datetime, timezone
from pathlib import Path


def write_report(incidents: list[dict], analysis: str, output_dir: str) -> Path:
    """Write a dated Markdown report from sanitised incident summaries."""

    if not isinstance(analysis, str) or not analysis.strip():
        raise ValueError("Analysis must be non-empty.")

    if not incidents:
        raise ValueError("At least one incident is required.")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)

    timestamp = datetime.now(timezone.utc)
    filename = f"incident-{timestamp.strftime('%Y%m%d-%H%M%S-%f')}.md"
    path = destination / filename

    lines = [
        "# Private AI Gateway — Incident Analysis",
        "",
        f"Generated (UTC): {timestamp.isoformat()}",
        "",
        "## Observed evidence",
        "",
    ]

    for incident in incidents:
        duration = incident["end"] - incident["start"]

        lines.append(
            f"- {incident['category']}: {incident['count']} events "
            f"between Unix timestamps {incident['start']} "
            f"and {incident['end']} "
            f"(observed interval: {duration:g} seconds)."
        )

    lines.extend([
        "",
        "## AI-generated analysis — unverified hypotheses",
        "",
        analysis.strip(),
        "",
        "## Evidence limitations",
        "",
        "- Model explanations are hypotheses, not confirmed root causes.",
        "- Source identities and request contents are not available in sanitised events.",
        "- No automated remediation has been performed.",
        "",
    ])

    with path.open("x", encoding="utf-8") as file:
        file.write("\n".join(lines))

    path.chmod(0o600)
    return path
