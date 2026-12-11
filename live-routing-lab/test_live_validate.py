import io
import os
import re
import runpy
import subprocess
import tempfile
import unittest

from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent

RUN = ROOT / "fixtures"

class NetworkValidationTests(unittest.TestCase):

    def validate(self, source, lab, failures):

        def router_name(command):
            prefix = f"clab-{lab}-"
            self.assertTrue(command[2].startswith(prefix))
            return command[2][len(prefix):]

        def mock_collect(command, **kwargs):
            router = router_name(command)

            mapping = {
                "show ip ospf neighbor json": "ospf",
                "show ip bgp summary json": "bgp",
                "show ip route json": "routes"
            }

            kind = mapping[command[-1]]

            return (source / f"{router}-{kind}.json").read_text()

        def mock_ping(command, **kwargs):
            router = router_name(command)
            output = (source / f"{router}-ping.txt").read_text()

            return subprocess.CompletedProcess(
                command,
                1 if failures else 0,
                stdout=output,
                stderr=""
            )

        output = io.StringIO()
        previous = Path.cwd()

        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)

                with patch("subprocess.check_output",
                           side_effect=mock_collect), \
                     patch("subprocess.run",
                           side_effect=mock_ping), \
                     patch("sys.argv",
                           ["live_validate.py", "--lab", lab]), \
                     redirect_stdout(output):

                    with self.assertRaises(SystemExit) as result:
                        runpy.run_path(
                            str(ROOT / "live_validate.py"),
                            run_name="__main__"
                        )

                self.assertEqual(
                    result.exception.code,
                    1 if failures else 0
                )

            finally:
                os.chdir(previous)

        report = output.getvalue()

        checks = re.findall(
            r"^\[(PASS|FAIL)\] (.+)$",
            report,
            re.MULTILINE
        )

        self.assertEqual(len(checks), 12)

        actual_failures = {
            name for status, name in checks
            if status == "FAIL"
        }

        self.assertEqual(actual_failures, failures)

    def test_healthy_baseline(self):
        self.validate(
            RUN / "healthy", "routing-lab", set()
        )

    def test_bgp_failure_detection(self):
        self.validate(
            RUN / "bgp-down",
            "routing-lab",
            {
                "R2 BGP peer AS 65002",
                "R3 BGP peer AS 65001",
                "R1 route 10.255.0.3/32",
                "R2 route 10.255.0.3/32",
                "R3 route 10.255.0.1/32",
                "R3 route 10.255.0.2/32",
                "10.255.0.1 -> 10.255.0.3",
                "10.255.0.3 -> 10.255.0.1"
            }
        )

    def test_post_recovery(self):
        self.validate(
            RUN / "recovered", "routing-lab", set()
        )

    def test_reproducible_deployment(self):
        self.validate(
            ROOT / "fixtures/repro",
            "routing-repro",
            set()
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
