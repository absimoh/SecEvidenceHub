import json
from pathlib import Path
from typing import Any

from .models import Finding, ImportSummary
from .normalize import CONTAINERS, normalize_record


def _records(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if not isinstance(data, dict):
        return []
    for key in CONTAINERS:
        value = data.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    if any(key in data for key in ("title", "name", "id", "rule_id", "description", "message")):
        return [data]
    return []


def import_file(path: str | Path) -> tuple[list[Finding], ImportSummary]:
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except OSError as exc:
        return [], ImportSummary(str(source), 0, 0, f"read error: {exc.__class__.__name__}")
    except json.JSONDecodeError as exc:
        return [], ImportSummary(str(source), 0, 0, f"invalid JSON at line {exc.lineno}, column {exc.colno}")

    raw_records = _records(data)
    findings = []
    skipped = 0
    source_tool = data.get("tool", "") if isinstance(data, dict) else ""
    for record in raw_records:
        finding = normalize_record(record, str(source), str(source_tool))
        if finding is None:
            skipped += 1
        else:
            findings.append(finding)
    skipped += max(0, len(data) - len(raw_records)) if isinstance(data, list) else 0
    return findings, ImportSummary(str(source), len(findings), skipped)
