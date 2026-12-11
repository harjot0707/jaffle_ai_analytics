# jaffle_ai_analytics

![Data pipeline architecture](docs/architecture.png)

A dbt analytics project whose metrics are **governed in a semantic layer** and exposed to AI agents over the **Model Context Protocol (MCP)**.

Ask Claude Code *"what was revenue by month?"* and it calls the MCP server, which queries the semantic layer — returning the governed number, not an ad-hoc SQL result.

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
