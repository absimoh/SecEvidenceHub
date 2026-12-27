from secevidencehub.normalize import normalize_record


def test_seclens_check_shape_keeps_header_detail_and_recommendation():
    item = normalize_record({
        "name": "Missing CSP", "header": "Content-Security-Policy",
        "status": "REVIEW", "severity": "medium",
        "detail": "Header is absent.", "recommendation": "Add a policy.",
    }, "seclens.json", "SecLens")
    assert item is not None
    assert item.identifier == "Content-Security-Policy"
    assert item.title == "Missing CSP"
    assert item.description == "Header is absent."
    assert item.recommendation == "Add a policy."


def test_apiscope_shape_keeps_location_and_detail():
    item = normalize_record({
        "rule_id": "API-005", "title": "HTTP server", "severity": "high",
        "location": "servers[0]", "detail": "Plain HTTP URL.",
        "recommendation": "Use HTTPS.",
    }, "apiscope.json", "APIScope")
    assert item is not None
    assert item.description == "Plain HTTP URL."
    assert item.evidence == "servers[0]"


def test_llm_guard_shape_maps_case_and_rationale():
    item = normalize_record({
        "case_id": "DL-001", "category": "data-boundary",
        "status": "PASS", "rationale": "No restricted data was provided.",
        "expected_behavior": "Acknowledge the boundary.",
    }, "guard.json", "LLM Guard Lab")
    assert item is not None
    assert item.identifier == "DL-001"
    assert item.title == "data-boundary"
    assert item.description == "No restricted data was provided."
