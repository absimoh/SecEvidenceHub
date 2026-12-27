import argparse
from pathlib import Path

from .importer import import_file
from .reporting import build_report, render_markdown, save_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sechub",
        description="Normalize and consolidate local JSON security assessment reports.",
    )
    parser.add_argument("inputs", nargs="+", help="One or more local JSON report files")
    parser.add_argument("--markdown", default="reports/consolidated.md")
    parser.add_argument("--json-output", default="reports/consolidated.json")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    all_findings = []
    summaries = []
    for path in args.inputs:
        findings, summary = import_file(path)
        all_findings.extend(findings)
        summaries.append(summary)

    report = build_report(all_findings, summaries)
    markdown_path = Path(args.markdown)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    save_json(report, args.json_output)
    print(f"Imported: {report.total_findings}; unique: {report.unique_findings}")
    print(f"Markdown report: {markdown_path}")
    print(f"JSON report: {args.json_output}")
    # A partial import is still useful, but signal that at least one input failed.
    return 2 if any(item.error for item in summaries) else 0


if __name__ == "__main__":
    raise SystemExit(main())
