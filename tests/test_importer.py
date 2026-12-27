import json
from secevidencehub.importer import import_file


def test_imports_findings_and_counts_skipped(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"findings": [
        {"id": "F-1", "title": "Issue"},
        {"timestamp": "now"}
    ]}), encoding="utf-8")
    findings, summary = import_file(path)
    assert len(findings) == 1
    assert summary.imported == 1
    assert summary.skipped == 1


def test_invalid_json_returns_error(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{", encoding="utf-8")
    findings, summary = import_file(path)
    assert findings == []
    assert "invalid JSON" in summary.error
