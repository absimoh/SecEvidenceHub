import json
from pathlib import Path
from typing import Any

from .models import Finding, ImportSummary
from .normalize import CONTAINERS, normalize_record


def _records(data: Any) -> tuple[list[dict[str, Any]], int]:
    """Return candidate records and the number of malformed entries."""
    if isinstance(data, list):
        records = []
        skipped = 0
        for item in data:
            if isinstance(item, dict):
                records.append(item)
            elif isinstance(item, str) and item.strip():
                records.append({"summary": item.strip()})
            else:
                skipped += 1
        return records, skipped
    if not isinstance(data, dict):
        return [], 1

    for key in CONTAINERS:
        value = data.get(key)
        if isinstance(value, list):
            records = []
            skipped = 0
            for item in value:
                if isinstance(item, dict):
                    records.append(item)
                    # AgentSec-style output nests useful item summaries inside each agent result.
                    nested = item.get("items")
                    if isinstance(nested, list):
                        for nested_item in nested:
                            if isinstance(nested_item, str) and nested_item.strip():
                                records.append({
                                    "title": f"{item.get('agent', 'Agent')} observation",
                                    "detail": nested_item.strip(),
                                    "severity": item.get("severity", "unknown"),
                                    "status": item.get("status", "unreviewed"),
                                })
                            elif isinstance(nested_item, dict):
                                records.append(nested_item)
                elif isinstance(item, str) and item.strip():
                    records.append({"summary": item.strip()})
                else:
                    skipped += 1
            return records, skipped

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
