
import logging
import random
import time
import uuid

from datetime import datetime

from .models import MachineInfo, TestResult


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/ate.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("ATE")


class ATESimulator:

    def __init__(self, machine_id="ATE-001"):

        self.machine_id = machine_id
        self.status = "READY"
        self.test_history = []

        logger.info(
            "ATE Simulator initialized: %s",
            self.machine_id
        )

    def get_machine_info(self):

        return MachineInfo(
            machine_id=self.machine_id,
            status=self.status,
            model="SIMULATED-ATE-V1",
            last_update=datetime.now().isoformat()
        )

    def run_test(self, dut_id: str):

        if self.status == "OFFLINE":
            raise RuntimeError("Equipment is offline")

        if self.status != "READY":
            raise RuntimeError(
                f"Equipment is not available: {self.status}"
            )

        if not dut_id or not dut_id.strip():
            raise ValueError("DUT ID cannot be empty")

        self.status = "RUNNING"

        logger.info(
            "Starting test for DUT: %s",
            dut_id
        )

        try:

            time.sleep(1)

            voltage = round(
                random.uniform(3.0, 3.6), 2
            )

            temperature = round(
                random.uniform(25.0, 60.0), 2
            )

            result_status = (
                "PASS"
                if 3.1 <= voltage <= 3.5
                and temperature <= 50
                else "FAIL"
            )

            result = TestResult(
                test_id=str(uuid.uuid4()),
                dut_id=dut_id,
                status=result_status,
                voltage=voltage,
                temperature=temperature,
                timestamp=datetime.now().isoformat()
            )

            self.test_history.append(result)

            logger.info(
                "Test completed: %s | DUT: %s",
                result_status,
                dut_id
            )

            return result

        finally:

            self.status = "READY"

    def get_test_history(self):

        return self.test_history

    def get_logs_summary(self):

        return {
            "machine_id": self.machine_id,
            "current_status": self.status,
            "total_tests": len(self.test_history),
            "passed": sum(
                1 for test in self.test_history
                if test.status == "PASS"
            ),
            "failed": sum(
                1 for test in self.test_history
                if test.status == "FAIL"
            )
        }
