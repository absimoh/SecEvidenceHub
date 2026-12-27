# SecEvidenceHub

**A local evidence normalizer and report aggregator for security assessment outputs.**

SecEvidenceHub collects JSON reports from separate security tools, maps recognizable records into a consistent finding format, removes exact duplicates, and produces a consolidated Markdown and JSON report.

## Why this project

Security assessments often produce separate outputs for web configuration reviews, API specification checks, research notes, agent-assisted triage, and LLM safety evaluations. SecEvidenceHub provides one local place to organize those outputs without pretending that different tools use identical scoring systems.

## Features

- Import one or more local JSON files.
- Recognize common finding containers such as `findings`, `results`, `issues`, and `vulnerabilities`.
- Normalize common fields into a consistent record.
- Preserve the original record as source data for traceability.
- Deduplicate identical normalized findings.
- Produce Markdown and JSON reports.
- Work offline; no network requests and no external services.

## Requirements

- Python 3.10+
- pip

## Install (Windows PowerShell)

    py -3 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -e ".[dev]"

## Run

    sechub examples/web-report.json examples/api-report.json

To process several files:

    sechub reports/web.json reports/api.json reports/llm.json --markdown reports/consolidated.md --json-output reports/consolidated.json

The input paths are local JSON files. The tool does not crawl directories recursively.

## Input compatibility

The importer looks for a list at the JSON root or under common keys: `findings`, `results`, `issues`, `vulnerabilities`, or `checks`. It also accepts a single object with recognizable finding fields.

Common fields are mapped when present:
- Identifier: `id`, `rule_id`, `check_id`, or `code`
- Title: `title`, `name`, `message`, or `summary`
- Description: `description`, `details`, or `rationale`
- Severity: `severity`, `risk`, or `priority`
- Status: `status`, `state`, or `result`
- Evidence: `evidence`, `proof`, or `details`
- Recommendation: `recommendation`, `remediation`, or `fix`

Unknown fields are retained inside `raw_record`. Input records that cannot be recognized are counted as skipped rather than silently converted into findings.

## Severity handling

Severity labels are preserved as supplied and mapped into broad display groups only when they match common labels. The tool does not calculate CVSS or claim that severity labels from different scanners are directly comparable.

## Limitations

- This is a report aggregation utility, not a scanner.
- It does not verify whether imported findings are true or current.
- Different tools may use different severity definitions.
- Flexible field detection can skip unfamiliar schemas; inspect the import summary.
- Deduplication is based on normalized text and source-independent identifiers, not proof that two issues have the same root cause.
- Human review is required before using consolidated results.

## Tests

    pytest -q

## Project structure

    secevidencehub/
    ├── cli.py
    ├── importer.py
    ├── models.py
    ├── normalize.py
    └── reporting.py
    examples/
    tests/
    .github/workflows/tests.yml
