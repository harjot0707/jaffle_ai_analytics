# jaffle_ai_analytics

![Analytics architecture](docs/architecture.png)

A dbt analytics project whose metrics are **governed in a semantic layer** and exposed to AI agents over the **Model Context Protocol (MCP)**.

Ask Claude Code *"what was revenue by month?"* and it calls the MCP server, which queries the semantic layer — returning the governed number, not an ad-hoc SQL result.

## Design decisions

| Decision | Alternatives | Choice | Why |
|---|---|---|---|
| Warehouse | Snowflake · BigQuery · Postgres | **DuckDB** | Embedded, single-file OLAP database — no server, no cloud account, nothing to provision. A reviewer clones and it runs in milliseconds. The trade-off (not a production multi-user warehouse) is deliberate: reviewer convenience beats production realism in a demo. |
| Commit `profiles.yml`? | Gitignore it (the norm) | **Commit it** | `profiles.yml` is normally gitignored because it holds warehouse credentials. DuckDB needs none, so the file contains zero secrets — committing it makes the project zero-config to run. Safe *only* because there's nothing to leak; flag it the moment this ever points at a real warehouse. |
| Agent protocol | Raw SQL · bespoke REST API | **MCP** | Exposing metrics as MCP tools lets any MCP client — Claude Code, Claude Desktop — query *governed* metrics over a standard interface. Raw SQL drifts; a bespoke API is one-off glue. MCP shows you understand how agents actually reach systems. |

## Demo

The differentiator in action — no setup required to *see* it work.

### 1. The governed number

```bash
.venv/bin/mf query --metrics revenue
```

```text
✔ Success 🦄 - query completed after 0.03 seconds
  revenue
---------
   167200
```

### 2. Claude Code querying the MCP server

Asked *"What was revenue by month?"* from the repo root:

```text
Thought for 7s, called metricflow 2 times

Revenue by month (from the revenue metric in the dbt semantic layer):

┌───────────────────┬─────────────┐
│       Month       │   Revenue   │
├───────────────────┼─────────────┤
│ 2018-01           │      49,600 │
├───────────────────┼─────────────┤
│ 2018-02           │      41,500 │
├───────────────────┼─────────────┤
│ 2018-03           │      62,200 │
├───────────────────┼─────────────┤
│ 2018-04           │      13,900 │
├───────────────────┼─────────────┤
│ 2018-05 → 2018-12 │ — (no data) │
└───────────────────┴─────────────┘

Total (Jan–Apr): 167,200
```

Notice Claude never writes SQL: it calls `list_metrics`, then `query_metric`, and receives the number the semantic layer computed — the same 167,200 proven below.

## Architecture

Raw CSVs → dbt models → semantic layer → MCP server → AI agent

| Layer | Where | What |
|---|---|---|
| Bronze | `seeds/` | Raw source CSVs |
| Silver | `models/staging/` | Cleaned `stg_*` models |
| Gold | `models/marts/` | `fct_orders`, `dim_customers`, `dim_dates` |
| Semantic | `models/marts/*.yml` | Metric definitions |
| MCP server | `metricflow_server.py` | Tools: `list_metrics`, `query_metric` |
| Test | `test_client.py` | In-process smoke test |

## Metrics

| Metric | Definition |
|---|---|
| `revenue` | `SUM(order_total)` |
| `order_count` | `COUNT(*)` |
| `average_order_value` | `AVG(order_total)` |

## The governance proof

`revenue` is defined **once** as `SUM(order_total)`. Sliced by month and re-summed:

49,600 + 41,500 + 62,200 + 13,900 = **167,200**

...the exact total. The definition can't drift, no matter who asks or how it's sliced.


## Production path

This runs manually because there is nothing to schedule — the whole pipeline is three deterministic commands. In production, the `dbt seed`/`dbt run` steps would become a scheduled job (dbt Cloud, or an Airflow DAG running `dbt run`), and the MCP server would run as a persistent service rather than a stdio process. Kept manual here deliberately: a reviewer should be able to run it in seconds, and nothing about the demo requires a scheduler.


## Setup

Requires Python 3.10+ (tested on 3.14).

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/dbt seed --profiles-dir .
.venv/bin/dbt run --profiles-dir .
```

## Verify

```bash
.venv/bin/python test_client.py
```

## Connect to Claude Code

From the repo root:

```bash
claude mcp add metricflow -- "$(pwd)/.venv/bin/python" "$(pwd)/metricflow_server.py"
```

Then ask: *"What metrics are available?"* or *"What was total revenue by month?"*
