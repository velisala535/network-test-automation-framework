import subprocess
import sys
import unittest
from pathlib import Path


LAB_FOLDER = Path(__file__).resolve().parent


class RoutingValidationTests(unittest.TestCase):
    def check_scenario(self, folder, expected_code, expected_lines):
        result = subprocess.run(
            [sys.executable, "validate.py", folder],
            cwd=LAB_FOLDER,
            capture_output=True,
            text=True,
        )

        self.assertEqual(
            result.returncode, expected_code, msg=result.stdout + result.stderr
        )
        self.assertCountEqual(result.stdout.splitlines(), expected_lines)

    def test_healthy_baseline(self):
        self.check_scenario("recovered", 0, [
            "PASS | branch-a | OSPF FULL | all required entries present",
            "PASS | branch-a | Required routes | all required entries present",
        ])

    def test_missing_route(self):
        self.check_scenario("degraded", 1, [
            "PASS | branch-a | OSPF FULL | all required entries present",
            "FAIL | branch-a | Required routes | missing 10.20.0.0/24",
        ])

    def test_neighbor_below_full(self):
        self.check_scenario("neighbor-degraded", 1, [
            "FAIL | branch-a | OSPF FULL | missing 10.0.0.1",
            "PASS | branch-a | Required routes | all required entries present",
        ])


if __name__ == "__main__":
    unittest.main()