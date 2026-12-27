from collections import Counter
import json
from pathlib import Path

from .models import ConsolidatedReport, Finding, ImportSummary

SEVERITY_GROUPS = {
    "critical": "critical", "crit": "critical",
    "high": "high",
    "medium": "medium", "moderate": "medium",
    "low": "low",
    "info": "informational", "informational": "informational",
    "unknown": "unknown",
}


def build_report(findings: list[Finding], summaries: list[ImportSummary]) -> ConsolidatedReport:
    unique: dict[str, Finding] = {}
    for finding in findings:
        unique.setdefault(finding.fingerprint, finding)
    counts = Counter(SEVERITY_GROUPS.get(item.severity.lower(), "unknown") for item in unique.values())
    order = ["critical", "high", "medium", "low", "informational", "unknown"]
    ordered = sorted(unique.values(), key=lambda item: (
        order.index(SEVERITY_GROUPS.get(item.severity.lower(), "unknown")),
        item.title.casefold(),
    ))
    return ConsolidatedReport(
        total_findings=len(findings),
        unique_findings=len(ordered),
        import_summaries=summaries,
        findings=ordered,
        severity_counts=dict(counts),
    )


def render_markdown(report: ConsolidatedReport) -> str:
    lines = [
        "# SecEvidenceHub — Consolidated Security Report", "",
        f"- Imported records: {report.total_findings}",
        f"- Unique normalized findings: {report.unique_findings}", "",
        "## Import summary", "",
        "| File | Imported | Skipped | Error |",
        "|---|---:|---:|---|",
    ]
    for item in report.import_summaries:
        lines.append(f"| {item.source_file} | {item.imported} | {item.skipped} | {item.error or '—'} |")
    lines += ["", "## Severity overview", ""]
    for key in ("critical", "high", "medium", "low", "informational", "unknown"):
        lines.append(f"- {key.title()}: {report.severity_counts.get(key, 0)}")
    lines += ["", "## Findings", ""]
    if not report.findings:
        lines.append("No recognizable findings were imported.")
    for item in report.findings:
        lines += [
            f"### {item.title}",
            f"- **Severity:** {item.severity}",
            f"- **Status:** {item.status}",
            f"- **Source:** {item.source_tool} (`{item.source_file}`)",
            f"- **Identifier:** {item.identifier or 'not supplied'}",
            f"- **Fingerprint:** `{item.fingerprint}`",
            f"- **Description:** {item.description or 'not supplied'}",
            f"- **Evidence:** {item.evidence or 'not supplied'}",
            f"- **Recommendation:** {item.recommendation or 'not supplied'}", "",
        ]
    lines += [
        "## Interpretation notes", "",
        "- Severity labels are preserved from source tools; their scales may not be comparable.",
        "- Deduplication is heuristic and uses normalized identifier, title, and description.",
        "- Imported evidence is not independently verified.",
        "- Human review is required before treating any item as a confirmed vulnerability.",
    ]
    return "\n".join(lines) + "\n"


def save_json(report: ConsolidatedReport, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report.as_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
