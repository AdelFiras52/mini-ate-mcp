
import pytest

from src.ate_simulator.equipment import ATESimulator


def test_initial_machine_status():
    ate = ATESimulator()

    info = ate.get_machine_info()

    assert info.status == "READY"
    assert info.machine_id == "ATE-001"


def test_run_test():
    ate = ATESimulator()

    result = ate.run_test("DUT-001")

    assert result.dut_id == "DUT-001"
    assert result.status in ["PASS", "FAIL"]
    assert 3.0 <= result.voltage <= 3.6
    assert 25.0 <= result.temperature <= 60.0


def test_test_history():
    ate = ATESimulator()

    ate.run_test("DUT-001")

    history = ate.get_test_history()

    assert len(history) == 1


def test_equipment_returns_to_ready():
    ate = ATESimulator()

    ate.run_test("DUT-001")

    assert ate.status == "READY"


def test_offline_equipment_rejects_test():
    ate = ATESimulator()
    ate.status = "OFFLINE"

    with pytest.raises(RuntimeError):
        ate.run_test("DUT-001")
