
from dataclasses import dataclass
from typing import Literal


MachineStatus = Literal[
    "READY",
    "RUNNING",
    "ERROR",
    "OFFLINE"
]


@dataclass
class TestResult:
    test_id: str
    dut_id: str
    status: Literal["PASS", "FAIL"]
    voltage: float
    temperature: float
    timestamp: str


@dataclass
class MachineInfo:
    machine_id: str
    status: MachineStatus
    model: str
    last_update: str
