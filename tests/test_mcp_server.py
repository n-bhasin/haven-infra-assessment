"""
B3: the test for the MCP tool. It talks to the server through the official SDK's client, the way
an AI assistant would, instead of calling the Python function directly.
"""
import asyncio
from pathlib import Path

from mcp import Client

from mcp_server.server import server

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def test_check_plan_tool_returns_the_addresses_missing_the_tag(monkeypatch):
    monkeypatch.setenv("HAVEN_PLAN_DIR", str(FIXTURES))

    async def talk_to_server():
        async with Client(server) as client:
            tools = await client.list_tools()
            result = await client.call_tool("check_plan", {"path": "plan.json"})
            outside = await client.call_tool("check_plan", {"path": "../README.md"})
            return tools, result, outside

    tools, result, outside = asyncio.run(talk_to_server())

    # One tool, and it's read-only.
    assert [tool.name for tool in tools.tools] == ["check_plan"]
    assert tools.tools[0].annotations.read_only_hint is True

    # It returns the addresses, not just pass/fail.
    assert result.is_error is False
    assert result.structured_content["passed"] is False
    assert result.structured_content["missing_tag"] == [
        "aws_lambda_function.mls_feed_sync",
        "aws_s3_bucket.listing_media",
        "aws_s3_bucket.scratch",
    ]
    assert result.structured_content["missing_count"] == 3

    # It can't read anything outside the plan folder.
    assert outside.is_error is True
