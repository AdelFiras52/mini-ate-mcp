
from dataclasses import asdict

from fastmcp import FastMCP

from src.ate_simulator.equipment import ATESimulator


mcp = FastMCP("Mini ATE MCP Server")

ate = ATESimulator()


@mcp.tool()
def get_machine_info() -> dict:
    """Retrieve information about the simulated ATE machine."""

    info = ate.get_machine_info()
    return asdict(info)


@mcp.tool()
def run_automated_test(dut_id: str) -> dict:
    """Execute a simulated test on a Device Under Test."""

    result = ate.run_test(dut_id)
    return asdict(result)


@mcp.tool()
def get_test_history() -> dict:
    """Retrieve the history of all executed tests."""

    history = ate.get_test_history()

    return {
        "total_tests": len(history),
        "history": [
            asdict(test)
            for test in history
        ]
    }


@mcp.tool()
def get_equipment_summary() -> dict:
    """Retrieve equipment test statistics."""

    return ate.get_logs_summary()


if __name__ == "__main__":
    mcp.run()
