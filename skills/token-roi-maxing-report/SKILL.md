---
name: token-roi-maxing-report
description: Build, refresh, validate, and publish the Token ROI-maxing report from Codex token usage data. Use when asked to create or update the "Operational Efficiency of My FY27 Codex Projects" dashboard, calendar heatmap, project composition chart, token/session/runtime KPIs, notes and credits, Oracle Autonomous DB upload, ORDS JSON export, APEX page, SharePoint/OneDrive page, or a similar reusable Codex token ROI reporting workflow.
---

# Token-ROI-Maxing-Report

Use this skill to maintain a source-backed Codex token ROI dashboard and report. Prefer the existing project scripts over rewriting logic.

## Quick Workflow

1. Locate the project root. Use the active TokenUsageProfiler workspace that contains `scripts/`, `reports/`, and `skills/token-roi-maxing-report/`.
2. Read `references/project-map.md` when working in the TokenUsageProfiler project, publishing to APEX/SharePoint, changing Oracle/ORDS behavior, or checking expected labels and URLs.
3. Regenerate data from local Codex logs with `python3 scripts/token_usage_daily_calendar.py`.
4. Regenerate the model tree sidecar with `python3 scripts/token_usage_sankey.py`; by default it aligns to `reports/token_usage_data.json`.
5. Regenerate the cost sidecar with `python3 scripts/token_usage_cost.py`; by default it uses `reports/token_usage_sankey.csv` and pricing assumptions/reference files.
6. Rebuild the dashboard HTML with `python3 scripts/build_sharepoint_calendar_page.py`.
7. Validate locally with `python3 skills/token-roi-maxing-report/scripts/validate_token_roi_report.py --project-root .`.
8. If Oracle data must be refreshed, upload with `.venv/bin/python scripts/upload_token_usage_to_oracle.py ... --password-prompt`, then export QA JSON with `.venv/bin/python scripts/export_oracle_token_usage_json.py ... --password-prompt`.
9. Verify the dashboard against local JSON using a localhost server from `reports/` and the URL `token_usage_calendar.html?data=token_usage_data.json`.
10. Publish only after verification. Use the APEX publishing script for APEX and the SharePoint connector for OneDrive/SharePoint file updates.

## Required Dashboard Content

Keep these user-facing elements unless the user explicitly changes them:

- Title and H1: `Operational Efficiency of My FY27 Codex Projects`
- Subtitle first line: `Based on Local Codex session logs for FY27, starting 1st June 2026.` Second line includes the run user plus run date/time.
- KPI cards: total tokens, total cost, total sessions, total run time, active days, calendar span
- Visuals: D3 project donut with project bar legend, daily token calendar with logarithmic daily line chart, Project Tokens per Day heatmap, Model wise Consumption sunburst from total tokens to model/mode, Token Type Relative Size bars for total/input/cached/uncached/output/reasoning output tokens, and Cost Estimate by token category and project
- Notes section: `This dashboard is not meant for token maxing. It is meant for every individual to assess their token efficiency.` plus `Roadmap will include the tracker for number of opportunities where the asset was deployed.` plus `In the next generation or the next release, the revenue from these projects would be added into the report.`
- Credits: the report owner and a contact email from the local report configuration
- Token labels in the calendar and charts must be abbreviated in millions with two decimals, for example `246.11M`

## Model And Cost Rollups

Use `python3 scripts/token_usage_by_model.py` when the user asks about model usage, Instant/Pro-style mode splits, or cost-center chargeback estimates.

The script extracts:

- Model from `turn_context.payload.model`
- Reasoning effort from `turn_context.payload.effort`
- Mode from `turn_context.payload.collaboration_mode_kind`
- Plan type from `token_count.payload.rate_limits.plan_type`
- Per-turn token deltas from `token_count.payload.info.last_token_usage`

Do not assume public pricing. Use `reports/token_price_assumptions.csv` for user-provided prices per 1M input, cached input, and output tokens. The script calculates `Estimated charge USD` only after those price fields are populated.
Use `reports/model_pricing_reference.md` or `reports/model_pricing_reference.csv` as the researched reference table before filling those assumption fields, and re-check official pricing if the estimate must be current.

## Data Rules

- Use local Codex session JSONL logs as source data unless the user supplies a different source.
- Start profiling on `2026-06-01` unless the user gives another start date.
- Exclude internal subagent/review sessions by default.
- Count each user-facing session on its session start date.
- Use the last cumulative `total_token_usage.total_tokens` value in a session log for tokens.
- Calculate runtime as elapsed time between the session start timestamp and the last timestamp observed in that session log.
- Store raw runtime as seconds and render it as readable duration, for example `9d 20h`.

## Safety And Credentials

- Never store or print database passwords, wallet passphrases, API keys, or private tokens in skill files, reports, or final replies.
- Use environment variables or password prompts for database operations.
- Treat public ORDS endpoints as sensitive because they can expose organization/project usage data. Do not create, refresh, or republish an unauthenticated public ORDS endpoint unless the user explicitly approves that action after being told the risk.
- Prefer local JSON export or authenticated/private hosting when explicit public sharing is not approved.

## Verification

Run syntax checks after edits:

```bash
python3 -m py_compile scripts/token_usage_daily_calendar.py scripts/token_usage_sankey.py scripts/token_usage_cost.py scripts/build_sharepoint_calendar_page.py scripts/upload_token_usage_to_oracle.py scripts/export_oracle_token_usage_json.py scripts/publish_token_usage_to_apex.py
```

Run the bundled validator:

```bash
python3 skills/token-roi-maxing-report/scripts/validate_token_roi_report.py --project-root .
```

For browser QA, serve the reports folder and load the local JSON override:

```bash
python3 -m http.server 4183 --bind 127.0.0.1
```

Then open `http://127.0.0.1:4183/token_usage_calendar.html?data=token_usage_data.json`.

## Publishing

- APEX: use `scripts/publish_token_usage_to_apex.py` and verify the printed public and static URLs.
- SharePoint/OneDrive: use the SharePoint connector to update `TokenUsageProfiler/token_usage_calendar.html` in the personal OneDrive site. Do not use browser upload flows unless connector access is unavailable and the user approves the fallback.
- After publishing, verify links with a read-only request or browser check. If the live ORDS handler has not been refreshed with runtime fields, the local page can show `Total run time` from `token_usage_data.json`, but the public endpoint may still omit runtime until explicitly approved and refreshed.
