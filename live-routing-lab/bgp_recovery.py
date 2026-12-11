import subprocess
import time

router = "clab-routing-lab-r2"
prefix = "10.255.0.3/32"

def run(*args):
    return subprocess.check_output(
        ["docker", "exec", router, *args],
        text=True,
        timeout=10
    )

def set_neighbor(command):
    run("vtysh",
        "-c", "configure terminal",
        "-c", "router bgp 65001",
        "-c", command,
        "-c", "end")

def route_present():
    return f"B>* {prefix}" in run(
        "vtysh", "-c", "show ip route bgp"
    )

def reachable():
    return subprocess.run(
        ["docker", "exec", router, "ping",
         "-I", "10.255.0.2", "-c", "1",
         "-W", "1", "10.255.0.3"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=10
    ).returncode == 0

if not route_present() or not reachable():
    raise RuntimeError("Baseline validation failed")

print("BGP baseline: PASS", flush=True)

try:
    set_neighbor("neighbor 10.0.23.2 shutdown")

    deadline = time.monotonic() + 10

    while route_present():
        if time.monotonic() >= deadline:
            raise RuntimeError("Route withdrawal failed")
        time.sleep(0.5)

    print("BGP route withdrawal: PASS", flush=True)

    start = time.monotonic()

    set_neighbor("no neighbor 10.0.23.2 shutdown")

    while time.monotonic() - start < 120:
        if route_present() and reachable():
            elapsed = time.monotonic() - start
            print("BGP recovery: PASS")
            print(f"Recovery time: {elapsed:.3f} seconds")
            print(f"Recovery time: {elapsed * 1000:.1f} ms")
            break

        time.sleep(0.5)
    else:
        raise RuntimeError("BGP recovery timeout")

finally:
    set_neighbor("no neighbor 10.0.23.2 shutdown")
