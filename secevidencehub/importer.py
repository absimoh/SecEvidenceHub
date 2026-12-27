import json
from pathlib import Path
from typing import Any

from .models import Finding, ImportSummary
from .normalize import CONTAINERS, normalize_record


def _records(data: Any) -> tuple[list[dict[str, Any]], int]:
    """Return candidate records and the number of malformed entries."""
    if isinstance(data, list):
        records = [item for item in data if isinstance(item, dict)]
        return records, len(data) - len(records)
    if not isinstance(data, dict):
        return [], 1

    for key in CONTAINERS:
        value = data.get(key)
        if isinstance(value, list):
            records = [item for item in value if isinstance(item, dict)]
            return records, len(value) - len(records)

    if any(key in data for key in (
        "title", "name", "id", "rule_id", "description", "detail", "message",
        "case_id", "category", "agent",
    )):
        return [data], 0
    return [], 1


def import_file(path: str | Path) -> tuple[list[Finding], ImportSummary]:
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except OSError as exc:
        return [], ImportSummary(str(source), 0, 0, f"read error: {exc.__class__.__name__}")
    except json.JSONDecodeError as exc:
        return [], ImportSummary(str(source), 0, 0, f"invalid JSON at line {exc.lineno}, column {exc.colno}")

    raw_records, skipped = _records(data)
    findings = []
    source_tool = data.get("tool", "") if isinstance(data, dict) else ""
    for record in raw_records:
        finding = normalize_record(record, str(source), str(source_tool))
        if finding is None:
            skipped += 1
        else:
            findings.append(finding)
    return findings, ImportSummary(str(source), len(findings), skipped)
