import hashlib
import re
from pathlib import Path
from typing import Any

from .models import Finding

ALIASES = {
    "identifier": ("id", "rule_id", "check_id", "code", "finding_id", "case_id", "header"),
    "title": ("title", "name", "message", "summary", "category", "agent"),
    "severity": ("severity", "risk", "priority", "level"),
    "status": ("status", "state", "result"),
    "description": ("description", "details", "detail", "rationale", "summary"),
    "evidence": ("evidence", "proof", "observed", "matched_value", "location", "header"),
    "recommendation": ("recommendation", "remediation", "fix", "mitigation", "defensive_recommendation"),
}
CONTAINERS = (
    "findings", "results", "issues", "vulnerabilities", "checks",
    "key_findings", "defensive_recommendations", "recommendations",
)


def _first(record: dict[str, Any], names: tuple[str, ...], default: str = "") -> str:
    for name in names:
        value = record.get(name)
        if value is not None and not isinstance(value, (dict, list)):
            return str(value)
    return default


def _clean(value: str) -> str:
    return re.sub(r"\\s+", " ", value).strip()


def normalize_record(record: dict[str, Any], source_file: str, source_tool: str = "") -> Finding | None:
    title = _clean(_first(record, ALIASES["title"]))
    identifier = _clean(_first(record, ALIASES["identifier"]))
    description = _clean(_first(record, ALIASES["description"]))
    if not title and not identifier and not description:
        return None

    severity = _clean(_first(record, ALIASES["severity"], "unknown")).lower()
    status = _clean(_first(record, ALIASES["status"], "unreviewed")).lower()
    evidence = _clean(_first(record, ALIASES["evidence"]))
    recommendation = _clean(_first(record, ALIASES["recommendation"]))
    title = title or identifier or "Untitled finding"
    source_tool = source_tool or _clean(_first(record, ("tool", "scanner", "source"), "unknown"))

    identity = "|".join((identifier.casefold(), title.casefold(), description.casefold()))
    fingerprint = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16]
    return Finding(
        fingerprint=fingerprint,
        source_file=Path(source_file).name,
        source_tool=source_tool,
        identifier=identifier,
        title=title,
        severity=severity,
        status=status,
        description=description,
        evidence=evidence,
        recommendation=recommendation,
        raw_record=record,
    )
