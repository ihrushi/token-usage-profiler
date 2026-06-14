# TokenUsageProfiler Project Map

Use this reference for the current Token ROI-maxing dashboard project.

## Project Root

Use the active TokenUsageProfiler project root. In local desktop runs, prefer the current working directory when it contains the `scripts/`, `reports/`, and `skills/token-roi-maxing-report/` folders.

## Core Files

- `scripts/token_usage_daily_calendar.py`: reads local Codex `sessions/**/*.jsonl`, computes daily tokens, project-day tokens, sessions, runtime, and writes the markdown report plus daily CSV/JSON.
- `scripts/token_usage_sankey.py`: reads local Codex session logs and writes model-tree-ready total/model/mode flow data, while keeping project columns in the CSV for cost estimates.
- `scripts/token_usage_cost.py`: converts model/mode/project token rows into estimated API-rate cost JSON/CSV using price assumptions or pricing reference fallback.
- `scripts/token_usage_by_model.py`: builds model, reasoning effort, mode, plan type, token breakdown, and optional cost-center chargeback CSVs.
- `scripts/token_usage_by_project.py`: builds project summary and detail CSVs with project descriptions.
- `scripts/build_sharepoint_calendar_page.py`: builds the dynamic Oracle-backed dashboard HTML, including the calendar heatmap, logarithmic daily line chart, model sunburst, token-size comparison, and cost visualizations.
- `scripts/upload_token_usage_to_oracle.py`: uploads CSV outputs to Oracle Autonomous DB.
- `scripts/configure_token_usage_ords.py`: configures the public ORDS JSON handler. Refresh only with explicit approval because it is unauthenticated.
- `scripts/export_oracle_token_usage_json.py`: exports latest Oracle rows to `reports/token_usage_data.json` for local QA.
- `scripts/publish_token_usage_to_apex.py`: publishes the dashboard to APEX static files and iframe page.
- `reports/token_usage_calendar.html`: generated dashboard.
- `reports/token_usage_data.json`: local Oracle read-back JSON for browser QA.
- `reports/token_usage_project_day.json`: project-by-day heatmap sidecar used by the dashboard.
- `reports/token_usage_report.md`: generated narrative report.
- `reports/token_usage_by_day.csv`: daily rows, including `Runtime seconds` and `Runtime`.
- `reports/token_usage_sankey.json`: model/mode sidecar used by the dashboard for total/model/mode flow.
- `reports/token_usage_sankey.csv`: model/mode/project token split used by downstream project-level cost estimates.
- `reports/token_usage_cost.json`: cost-estimate sidecar used by the dashboard for cost split and project cost visualization.
- `reports/token_usage_cost.csv`: audit table for estimated cost by model and project.
- `reports/token_usage_by_model.csv`: model/mode total rows for chargeback analysis.
- `reports/token_usage_by_model_day.csv`: daily model/mode rows for chargeback analysis.
- `reports/token_price_assumptions.csv`: user-maintained pricing inputs per model, effort, mode, and plan type.
- `reports/model_pricing_reference.md`: researched OpenAI pricing reference for model chargeback assumptions.
- `reports/model_pricing_reference.csv`: spreadsheet-ready version of the pricing reference table.
- `reports/token_usage_summary_by_project.csv`: project totals and descriptions.
- `reports/token_usage_detail.csv`: project/date detail rows.
- `reports/d3.v7.min.js`: local D3 dependency used by the dashboard.

## Current Labels

- Dashboard title: `Operational Efficiency of My FY27 Codex Projects`
- Dashboard subtitle: first line `Based on Local Codex session logs for FY27, starting 1st June 2026.`; second line `Run by Hrushikesh Khopkar on <run date/time>.`
- KPI cards: total tokens, total cost, total sessions, total run time, active days, calendar span
- Notes text: `This dashboard is not meant for token maxing. It is meant for every individual to assess their token efficiency.` plus `Roadmap will include the tracker for number of opportunities where the asset was deployed.` plus `In the next generation or the next release, the revenue from these projects would be added into the report.`
- Credit email: use the local report owner/contact configuration; do not commit personal contact addresses in this reference.

## Current Public Links

Do not commit organization-specific public URLs to this skill. Keep live APEX, SharePoint/OneDrive, and ORDS links in a local untracked note or in the deployment system that owns them.

- APEX public page: `<apex-public-page-url>`
- APEX static HTML: `<apex-static-html-url>`
- SharePoint/OneDrive HTML: `<sharepoint-or-onedrive-html-url>`
- ORDS JSON endpoint: `<ords-json-endpoint-url>`

## SharePoint Connector Values

Use placeholders in committed skill references. Fill these values from the user's authenticated SharePoint context at publish time.

- Hostname: `<sharepoint-hostname>`
- Site path: `<sharepoint-site-path>`
- File path: `<target-folder>/token_usage_calendar.html`
- Local file URI: `<project-root>/reports/token_usage_calendar.html`
- MIME type: `text/html`

## APEX Defaults

Use local deployment configuration or prompt for these values at publish time.

- Workspace: `<apex-workspace>`
- App ID: `<apex-app-id>`
- App alias: `<apex-app-alias>`
- Page alias: `<apex-page-alias>`
- Public page preference: confirm with the user before publishing a public page

## Typical Commands

Regenerate local source data and report:

```bash
python3 scripts/token_usage_daily_calendar.py
python3 scripts/token_usage_sankey.py
python3 scripts/token_usage_cost.py
python3 scripts/token_usage_by_model.py
python3 scripts/build_sharepoint_calendar_page.py
```

Upload to Oracle:

```bash
.venv/bin/python scripts/upload_token_usage_to_oracle.py --reports-dir reports --wallet-dir <wallet-dir> --dsn <dsn> --user <db-user> --password-prompt
```

Export latest Oracle rows to local QA JSON:

```bash
.venv/bin/python scripts/export_oracle_token_usage_json.py --wallet-dir <wallet-dir> --dsn <dsn> --user <db-user> --password-prompt
```

Refresh ORDS only after explicit approval:

```bash
.venv/bin/python scripts/configure_token_usage_ords.py --wallet-dir <wallet-dir> --dsn <dsn> --user <db-user> --allow-public-read --print-url --password-prompt
```

Publish APEX:

```bash
.venv/bin/python scripts/publish_token_usage_to_apex.py --wallet-dir <wallet-dir> --dsn <dsn> --user <db-user> --workspace <apex-workspace> --password-prompt
```

Local browser QA:

```bash
cd reports
python3 -m http.server 4183 --bind 127.0.0.1
```

Open `http://127.0.0.1:4183/token_usage_calendar.html?data=token_usage_data.json`.
