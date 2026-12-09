"""Post-change routing validation. Run against a local snapshot folder."""
import argparse
import json
import sys
from pathlib import Path
import re
from ipaddress import IPv4Address, IPv4Network

ROOT = Path(__file__).resolve().parent


def evaluate(snapshot):
    intent = json.loads((ROOT / "intent.json").read_text())
    for branch, policy in intent.items():
        peers = set()
        lines = (snapshot / f"{branch}-neighbors.txt").read_text().splitlines()
        if not lines or not lines[0].startswith("Neighbor ID"):
            raise ValueError("Expected neighbor table header")
        for line in lines[1:]:
            fields = line.split()
            if len(fields) != 6:
                raise ValueError(f"Malformed neighbor row: {line}")
            peer = str(IPv4Address(fields[0]))
            if fields[2].split("/")[0] == "FULL":
                peers.add(peer)
        routes = set()
        for line in (snapshot / f"{branch}-routes.txt").read_text().splitlines():
            match = re.fullmatch(r"O(?: IA| E1| E2)?\s+(\S+/\d+)\s+\[\d+/\d+\] via .+", line)
            if not match:
                raise ValueError(f"Unsupported route row: {line}")
            routes.add(str(IPv4Network(match[1])))
        for check, expected, actual in [
            ("OSPF FULL", policy["neighbors"], peers),
            ("Required routes", policy["required_routes"], routes),
        ]:
            missing = sorted(set(expected) - actual)
            yield branch, check, not missing, "missing " + ", ".join(missing) if missing else "all required entries present"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Directory containing the observed data")
    args = parser.parse_args()
    try:
        checks = list(evaluate(args.snapshot))
        if not checks:
            raise ValueError("No checks produced")
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    for subject, check, passed, detail in checks:
        status = "PASS" if passed else "FAIL"
        print(f"{status} | {subject} | {check} | {detail}")
    return 0 if all(passed for _, _, passed, _ in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
