from secevidencehub.models import ImportSummary
from secevidencehub.normalize import normalize_record
from secevidencehub.reporting import build_report, render_markdown


def test_deduplicates_and_renders():
    a = normalize_record({"id": "F-1", "title": "Same issue", "severity": "high"}, "a.json")
    b = normalize_record({"id": "F-1", "title": "Same issue", "severity": "high"}, "b.json")
    report = build_report([a, b], [ImportSummary("a.json", 1, 0), ImportSummary("b.json", 1, 0)])
    assert report.total_findings == 2
    assert report.unique_findings == 1
    assert report.severity_counts["high"] == 1
    assert "Same issue" in render_markdown(report)
