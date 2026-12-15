import pytest

from fastmcp import Client
from server import mcp


@pytest.mark.asyncio
async def test_mcp_tool_discovery():

    async with Client(mcp) as client:

        tools = await client.list_tools()

        tool_names = [tool.name for tool in tools]

        assert "get_machine_info" in tool_names
        assert "run_automated_test" in tool_names
        assert "get_test_history" in tool_names
        assert "get_equipment_summary" in tool_names


@pytest.mark.asyncio
async def test_get_machine_info():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "get_machine_info",
            {}
        )

        assert result.data["machine_id"] == "ATE-001"
        assert result.data["status"] == "READY"


@pytest.mark.asyncio
async def test_run_automated_test():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "run_automated_test",
            {"dut_id": "DUT-TEST-001"}
        )

        assert result.data["dut_id"] == "DUT-TEST-001"
        assert result.data["status"] in ["PASS", "FAIL"]


@pytest.mark.asyncio
async def test_get_test_history():

    async with Client(mcp) as client:

        result_before = await client.call_tool(
            "get_test_history",
            {}
        )

        initial_count = result_before.data["total_tests"]

        await client.call_tool(
            "run_automated_test",
            {"dut_id": "DUT-HISTORY-001"}
        )

        result_after = await client.call_tool(
            "get_test_history",
            {}
        )

        assert (
            result_after.data["total_tests"]
            == initial_count + 1
        )

        dut_ids = [
            test["dut_id"]
            for test in result_after.data["history"]
        ]

        assert "DUT-HISTORY-001" in dut_ids

@pytest.mark.asyncio
async def test_get_equipment_summary():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "get_equipment_summary",
            {}
        )

        assert "total_tests" in result.data
        assert "passed" in result.data
        assert "failed" in result.data