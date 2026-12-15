
from src.ate_simulator.equipment import ATESimulator

ate = ATESimulator()

print("\n--- MACHINE INFORMATION ---")
print(ate.get_machine_info())

print("\n--- EXECUTING TEST ---")
result = ate.run_test("DUT-001")
print(result)

print("\n--- TEST HISTORY ---")
print(ate.get_test_history())

print("\n--- EQUIPMENT SUMMARY ---")
print(ate.get_logs_summary())
