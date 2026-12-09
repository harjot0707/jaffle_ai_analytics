# metricflow_server.py   <-- do NOT name it mcp.py; that shadows the package
"""MCP server exposing the jaffle semantic layer's metrics over stdio."""
import logging
import subprocess
import os
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

logger = logging.getLogger(__name__)

PROJECT_DIR = Path(__file__).parent
MF_BIN = str(PROJECT_DIR / ".venv" / "bin" / "mf")

mcp = MCPServer(
    "jaffle-ai-analytics",
    instructions="Query the governed metrics in the dbt semantic layer via MetricFlow.",
)

def _run_mf(*args: str) -> str:
    cmd = [MF_BIN, *args]
    logger.info("running: %s", " ".join(cmd))
    env = {**os.environ, "DBT_PROFILES_DIR": str(PROJECT_DIR)}
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=PROJECT_DIR, env=env)
    if proc.returncode != 0:
        raise ToolError(proc.stderr.strip() or f"mf exited {proc.returncode}")
    return proc.stdout.strip()

@mcp.tool()
def list_metrics() -> str:
    """List the metrics available in the semantic layer."""
    return _run_mf("list", "metrics")

@mcp.tool()
def query_metric(metric: str, group_by: str | None = None) -> str:
    """Query one metric, optionally grouped by a dimension.

    Args:
        metric: Metric name, e.g. 'revenue'.
        group_by: Optional dimension, e.g. 'metric_time__month'.
    """
    args = ["query", "--metrics", metric]
    if group_by:
        args += ["--group-by", group_by, "--order", group_by]
    return _run_mf(*args)

if __name__ == "__main__":
    mcp.run()   # stdio by default
