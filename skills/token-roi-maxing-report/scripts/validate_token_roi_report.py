#!/usr/bin/env python3
"""Validate core Token ROI-maxing report artifacts."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


EXPECTED_TITLE = "Operational Efficiency of My FY27 Codex Projects"
EXPECTED_SUBTITLE_SOURCE = '"Based on " + sourceName'
EXPECTED_SUBTITLE_RUN = '"Run by " + runUser'
EXPECTED_NOTE = (
    "Roadmap will include the tracker for number of opportunities where the asset was deployed."
)
EXPECTED_REVENUE_NOTE = (
    "In the next generation or the next release, the revenue from these projects would be added into the report."
)
EXPECTED_CREDIT_LABEL = "Credits:"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path.cwd(),
        help="TokenUsageProfiler project root. Default: current working directory.",
    )
    return parser.parse_args()


def require(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def read_text(path: Path, failures: list[str]) -> str:
    if not path.exists():
        failures.append(f"Missing file: {path}")
        return ""
    return path.read_text(encoding="utf-8")


def validate_html(root: Path, failures: list[str]) -> None:
    html = read_text(root / "reports" / "token_usage_calendar.html", failures)
    if not html:
        return
    require(f"<title>{EXPECTED_TITLE}</title>" in html, "HTML title is not current.", failures)
    require(f"<h1>{EXPECTED_TITLE}</h1>" in html, "HTML H1 is not current.", failures)
    for label in (
        "Total tokens",
        "Total cost",
        "Total sessions",
        "Total run time",
        "1. Project wise Tokens",
        "Day wise Consumption",
        "Project Tokens per Day",
        "Model wise Consumption",
        "Token Type Relative Size",
        "Cost Estimate",
        "Notes",
        EXPECTED_NOTE,
        EXPECTED_REVENUE_NOTE,
        EXPECTED_CREDIT_LABEL,
    ):
        require(label in html, f"HTML is missing required text: {label}", failures)
    require("mailto:" in html, "HTML is missing credit contact link.", failures)
    require("formatTokensMillions" in html, "HTML is missing token-million formatter.", failures)
    require("formatDuration" in html, "HTML is missing runtime formatter.", failures)
    require(EXPECTED_SUBTITLE_SOURCE in html, "HTML is missing source-backed subtitle text.", failures)
    require(EXPECTED_SUBTITLE_RUN in html, "HTML is missing run-user subtitle text.", failures)
    require("formatRunDateTime(data.runDatetime)" in html, "HTML is missing run-date subtitle formatter.", failures)
    require("subtitleElement.replaceChildren()" in html, "HTML is missing two-line subtitle rendering.", failures)
    require("calendar-log-line" in html, "HTML is missing daily logarithmic line chart.", failures)
    require("scaleLog" in html, "HTML is missing logarithmic scale for daily line chart.", failures)
    require("renderProjectDay" in html, "HTML is missing project-day renderer.", failures)
    require("project-day-heatmap" in html, "HTML is missing project-day heatmap container.", failures)
    require("renderModelTree" in html, "HTML is missing model tree renderer.", failures)
    require("model-tree" in html, "HTML is missing model tree container.", failures)
    require("renderTokenSize" in html, "HTML is missing token-size renderer.", failures)
    require("token-size-chart" in html, "HTML is missing token-size chart container.", failures)
    require("renderCost" in html, "HTML is missing cost renderer.", failures)


def validate_report(root: Path, failures: list[str]) -> None:
    report = read_text(root / "reports" / "token_usage_report.md", failures)
    if not report:
        return
    for label in (
        f"# {EXPECTED_TITLE}",
        "Total sessions",
        "Total run time",
        "## Notes",
        EXPECTED_NOTE,
        EXPECTED_REVENUE_NOTE,
    ):
        require(label in report, f"Markdown report is missing required text: {label}", failures)


def validate_daily_csv(root: Path, failures: list[str]) -> None:
    csv_path = root / "reports" / "token_usage_by_day.csv"
    if not csv_path.exists():
        failures.append(f"Missing file: {csv_path}")
        return
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or [])
        for field in ("Date", "Tokens used", "Sessions", "Runtime seconds", "Runtime"):
            require(field in fieldnames, f"Daily CSV is missing column: {field}", failures)
        rows = list(reader)
    require(bool(rows), "Daily CSV has no data rows.", failures)


def validate_json(root: Path, failures: list[str], warnings: list[str]) -> None:
    json_path = root / "reports" / "token_usage_data.json"
    if not json_path.exists():
        warnings.append(f"Optional local Oracle QA JSON not found: {json_path}")
        return
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    summary = payload.get("summary") or {}
    days = payload.get("days") or []
    project_days = payload.get("projectDays") or {}
    require(isinstance(days, list) and bool(days), "QA JSON has no day rows.", failures)
    require(
        isinstance(project_days.get("cells"), list) and bool(project_days.get("cells")),
        "QA JSON has no project-day cells.",
        failures,
    )
    if "totalSessions" not in summary:
        warnings.append("QA JSON summary does not include totalSessions.")
    if "totalRuntimeSeconds" not in summary:
        warnings.append("QA JSON summary does not include totalRuntimeSeconds.")
    project_day_path = root / "reports" / "token_usage_project_day.json"
    require(project_day_path.exists(), f"Missing project-day JSON: {project_day_path}", failures)


def validate_model_tree(root: Path, failures: list[str], warnings: list[str]) -> None:
    json_path = root / "reports" / "token_usage_sankey.json"
    csv_path = root / "reports" / "token_usage_sankey.csv"
    if not json_path.exists():
        failures.append(f"Missing model tree JSON: {json_path}")
        return
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    nodes = payload.get("nodes") or []
    links = payload.get("links") or []
    summary = payload.get("summary") or {}
    require(isinstance(nodes, list) and bool(nodes), "Model tree JSON has no nodes.", failures)
    require(isinstance(links, list) and bool(links), "Model tree JSON has no links.", failures)
    for required_node in ("total:tokens",):
        require(
            any(node.get("id") == required_node for node in nodes if isinstance(node, dict)),
            f"Model tree JSON is missing node: {required_node}",
            failures,
        )
    require(
        any(node.get("kind") == "model" for node in nodes if isinstance(node, dict)),
        "Model tree JSON is missing model nodes.",
        failures,
    )
    require(
        any(node.get("kind") == "mode" for node in nodes if isinstance(node, dict)),
        "Model tree JSON is missing mode nodes.",
        failures,
    )
    require(
        not any(node.get("kind") in {"token_type", "project"} for node in nodes if isinstance(node, dict)),
        "Model tree JSON should only use total, model, and mode nodes.",
        failures,
    )
    require(int(summary.get("totalTokens") or 0) > 0, "Model tree JSON totalTokens is not positive.", failures)
    if csv_path.exists():
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            fieldnames = set(reader.fieldnames or [])
            for field in ("Model", "Mode", "Project", "Input tokens", "Output tokens", "Total tokens"):
                require(field in fieldnames, f"Model tree CSV is missing column: {field}", failures)
    else:
        warnings.append(f"Optional model tree CSV not found: {csv_path}")

    data_json_path = root / "reports" / "token_usage_data.json"
    if data_json_path.exists():
        data_payload = json.loads(data_json_path.read_text(encoding="utf-8"))
        data_total = int(((data_payload.get("summary") or {}).get("totalTokens")) or 0)
        model_tree_total = int(summary.get("totalTokens") or 0)
        if data_total and model_tree_total and data_total != model_tree_total:
            warnings.append(
                "Model tree total does not match QA JSON total. Regenerate token_usage_sankey.py after token_usage_daily_calendar.py."
            )


def validate_cost(root: Path, failures: list[str], warnings: list[str]) -> None:
    json_path = root / "reports" / "token_usage_cost.json"
    csv_path = root / "reports" / "token_usage_cost.csv"
    if not json_path.exists():
        failures.append(f"Missing cost JSON: {json_path}")
        return
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    summary = payload.get("summary") or {}
    breakdown = payload.get("breakdown") or []
    projects = payload.get("projects") or []
    rates = payload.get("rates") or []
    require(float(summary.get("totalCostUSD") or 0) > 0, "Cost JSON totalCostUSD is not positive.", failures)
    require(isinstance(breakdown, list) and bool(breakdown), "Cost JSON has no breakdown rows.", failures)
    require(isinstance(projects, list) and bool(projects), "Cost JSON has no project rows.", failures)
    require(isinstance(rates, list) and bool(rates), "Cost JSON has no pricing rates.", failures)
    if csv_path.exists():
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            fieldnames = set(reader.fieldnames or [])
            for field in ("Project", "Total cost USD", "Pricing source", "Pricing note"):
                require(field in fieldnames, f"Cost CSV is missing column: {field}", failures)
    else:
        warnings.append(f"Optional cost CSV not found: {csv_path}")


def main() -> int:
    args = parse_args()
    root = args.project_root.expanduser().resolve()
    failures: list[str] = []
    warnings: list[str] = []

    validate_html(root, failures)
    validate_report(root, failures)
    validate_daily_csv(root, failures)
    validate_json(root, failures, warnings)
    validate_model_tree(root, failures, warnings)
    validate_cost(root, failures, warnings)
    require((root / "reports" / "d3.v7.min.js").exists(), "Missing local D3 file.", failures)

    for warning in warnings:
        print(f"WARNING: {warning}")
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("OK: Token ROI-maxing report artifacts passed validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
