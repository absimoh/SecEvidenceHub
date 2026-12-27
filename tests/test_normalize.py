from secevidencehub.normalize import normalize_record


def test_normalizes_common_fields():
    item = normalize_record(
        {"rule_id": "API-1", "name": "HTTP server", "risk": "High", "details": "Plain HTTP"},
        "api.json",
    )
    assert item is not None
    assert item.identifier == "API-1"
    assert item.title == "HTTP server"
    assert item.severity == "high"


def test_unrecognized_record_is_skipped():
    assert normalize_record({"timestamp": "today"}, "other.json") is None
