from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Finding:
    fingerprint: str
    source_file: str
    source_tool: str
    identifier: str
    title: str
    severity: str
    status: str
    description: str
    evidence: str
    recommendation: str
    raw_record: dict[str, Any]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ImportSummary:
    source_file: str
    imported: int
    skipped: int
    error: str = ""


@dataclass
class ConsolidatedReport:
    total_findings: int
    unique_findings: int
    import_summaries: list[ImportSummary]
    findings: list[Finding]
    severity_counts: dict[str, int]

    def as_dict(self) -> dict[str, Any]:
        return {
            "total_findings": self.total_findings,
            "unique_findings": self.unique_findings,
            "import_summaries": [asdict(item) for item in self.import_summaries],
            "severity_counts": self.severity_counts,
            "findings": [item.as_dict() for item in self.findings],
        }
