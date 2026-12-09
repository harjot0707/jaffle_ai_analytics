import asyncio

from mcp import Client
from mcp.types import TextContent

from metricflow_server import mcp


async def main() -> None:
    async with Client(mcp, raise_exceptions=True) as client:
        tools = await client.list_tools()
        print("Registered tools:", [t.name for t in tools.tools])

        for name, args in [
            ("list_metrics", {}),
            ("query_metric", {"metric": "revenue", "group_by": "metric_time__month"}),
        ]:
            result = await client.call_tool(name, args)
            assert not result.is_error, result.content
            print(f"\n--- {name} ---")
            print("\n".join(b.text for b in result.content if isinstance(b, TextContent)))


if __name__ == "__main__":
    asyncio.run(main())
