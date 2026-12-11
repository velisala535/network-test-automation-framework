import argparse
import json
import re
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Live Network Assurance Validator"
)
parser.add_argument(
    "--lab",
    choices=["routing-lab", "routing-repro"],
    default="routing-lab"
)
args = parser.parse_args()

lab = args.lab

evidence = Path(
    "evidence/live" if lab == "routing-lab"
    else "evidence/repro"
)

print(f"Target lab: {lab}")
evidence.mkdir(parents=True, exist_ok=True)

results = []

def run(router, *args):
    return subprocess.check_output(
        ["docker", "exec", f"clab-{lab}-{router}", *args],
        text=True,
        timeout=20
    )

def collect(router, command, name):
    data = json.loads(run(router, "vtysh", "-c", command))
    (evidence / f"{router}-{name}.json").write_text(
        json.dumps(data, indent=2)
    )
    return data

def check(name, passed):
    results.append(bool(passed))
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}", flush=True)

print("\n=== LIVE NETWORK VALIDATION ===\n")

# 1. OSPF adjacency validation
for router, neighbor in [
    ("r1", "10.255.0.2"),
    ("r2", "10.255.0.1")
]:
    data = collect(
        router, "show ip ospf neighbor json", "ospf"
    )
    peers = data.get("neighbors", {}).get(neighbor, [])

    check(
        f"{router.upper()} OSPF neighbor {neighbor}",
        any(p.get("converged") == "Full" for p in peers)
    )

# 2. BGP session and prefix validation
for router, neighbor, asn, received, sent in [
    ("r2", "10.0.23.2", 65002, 1, 2),
    ("r3", "10.0.23.1", 65001, 2, 1)
]:
    data = collect(
        router, "show ip bgp summary json", "bgp"
    )
    table = data.get("ipv4Unicast", data)
    peer = table.get("peers", {}).get(neighbor, {})

    check(
        f"{router.upper()} BGP peer AS {asn}",
        peer.get("state") == "Established"
        and peer.get("remoteAs") == asn
        and peer.get("pfxRcd") == received
        and peer.get("pfxSnt") == sent
    )

# 3. Routing and forwarding table validation
intent = {
    "r1": [
        ("10.255.0.2/32", "ospf", "10.0.12.2"),
        ("10.255.0.3/32", "ospf", "10.0.12.2")
    ],
    "r2": [
        ("10.255.0.1/32", "ospf", "10.0.12.1"),
        ("10.255.0.3/32", "bgp", "10.0.23.2")
    ],
    "r3": [
        ("10.255.0.1/32", "bgp", "10.0.23.1"),
        ("10.255.0.2/32", "bgp", "10.0.23.1")
    ]
}

for router, routes in intent.items():
    data = collect(router, "show ip route json", "routes")

    for prefix, protocol, nexthop in routes:
        valid = any(
            route.get("protocol") == protocol
            and route.get("selected") is True
            and route.get("installed") is True
            and any(
                nh.get("ip") == nexthop
                and nh.get("fib") is True
                for nh in route.get("nexthops", [])
            )
            for route in data.get(prefix, [])
        )

        check(f"{router.upper()} route {prefix}", valid)

# 4. End-to-end connectivity validation
for router, source, destination in [
    ("r1", "10.255.0.1", "10.255.0.3"),
    ("r3", "10.255.0.3", "10.255.0.1")
]:
    ping = subprocess.run(
        ["docker", "exec", f"clab-{lab}-{router}",
         "ping", "-I", source, "-c", "4", "-W", "1",
         destination],
        capture_output=True,
        text=True,
        timeout=20
    )

    (evidence / f"{router}-ping.txt").write_text(
        ping.stdout + ping.stderr
    )

    check(
        f"{source} -> {destination}",
        ping.returncode == 0 and bool(re.search(
            r"4 packets transmitted, 4 (?:packets )?received, 0% packet loss",
            ping.stdout
        ))
    )

# 5. Final engineering summary
passed = sum(results)
total = len(results)

print("\n=== VALIDATION SUMMARY ===")
print(f"Total checks: {total}")
print(f"Passed: {passed}")
print(f"Failed: {total - passed}")
print(f"Success rate: {passed / total * 100:.2f}%")
print("Overall:", "PASS" if all(results) else "FAIL")

raise SystemExit(0 if all(results) else 1)
