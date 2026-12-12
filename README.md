# Network Test Automation Framework

I built a three-router lab to answer a practical question. When a BGP session comes back up, can traffic cross the network again?

My Python validator checks OSPF neighbors, BGP sessions, routes and end-to-end reachability. **One BGP shutdown triggered eight failed checks. After recovery, all 12 checks passed.**

[![Network Automation CI](https://github.com/velisala535/network-test-automation-framework/actions/workflows/routing-tests.yml/badge.svg?branch=main)](https://github.com/velisala535/network-test-automation-framework/actions/workflows/routing-tests.yml)
[![Live Network Assurance CI](https://github.com/velisala535/network-test-automation-framework/actions/workflows/live-routing-tests.yml/badge.svg?branch=main)](https://github.com/velisala535/network-test-automation-framework/actions/workflows/live-routing-tests.yml)

[Run the tests](#run-the-tests) · [Inspect the validator](live-routing-lab/live_validate.py) · [View the lab results](live-routing-lab/live-validation-results.txt)

## What broke when BGP went down?

```mermaid
flowchart LR
    R1["R1 · 10.255.0.1"] <-->|OSPF area 0| R2["R2 · AS 65001"]
    R2 <-->|eBGP| R3["R3 · AS 65002"]
```

R2 redistributes routes between OSPF and BGP using route maps and prefix filters. When I shut down the R2–R3 BGP session, R1 and R2 remained OSPF neighbors, but R1 lost its route to R3. A healthy OSPF adjacency alone would have missed the outage.

| Recorded scenario | Passed | Failed |
|---|---:|---:|
| Healthy baseline | 12 | 0 |
| R2–R3 BGP session shut down | 4 | 8 |
| After recovery | 12 | 0 |
| Second deployment from saved configurations | 12 | 0 |

The [regression test](live-routing-lab/test_live_validate.py) checks exactly which results changed.

- **2 BGP checks** failed because both routers lost their peer.
- **4 route checks** failed. R1 and R2 lost the route to R3's loopback. R3 lost the routes to both R1 and R2 loopbacks.
- **2 ping checks** failed between R1 and R3, one in each direction.

This topology has a single path. The exercise measures restoration after an outage. Testing uninterrupted service during a failure would require a redundant path.

[Router configurations](live-routing-lab/configs/) · [Containerlab topology](live-routing-lab/topology.repro.clab.yml) · [Captured scenarios](live-routing-lab/fixtures/) · [Second deployment results](live-routing-lab/reproducibility-results.txt)

## How I measured recovery

**BGP · 2.585 seconds in one run.** After confirming route withdrawal, the [Python timer](live-routing-lab/bgp_recovery.py) starts immediately before re-enabling the neighbor on R2. It stops when R2 sees the BGP route to `10.255.0.3/32` and a ping from R2's loopback to R3's loopback succeeds. The script waits 0.5 seconds between unsuccessful attempts. The [recorded time](live-routing-lab/bgp-recovery-results.txt) includes command execution and polling delays.

That timer covers R2 to R3. The separate 12-check validation also tests R1 to R3 in both directions.

**OSPF · 15.549 seconds in one interactive test.** The [lab notes](live-routing-lab/README.md) document this observation. The two runs used different methods, so they cannot establish which protocol recovers faster or predict production availability.

## Run the tests

### Replay captured results offline

Use Python 3 and Bash. The four tests replay recorded router responses and ping outcomes without starting Docker.

```bash
git clone https://github.com/velisala535/network-test-automation-framework.git
cd network-test-automation-framework/live-routing-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest -v test_live_validate
```

Expect `Ran 4 tests` and `OK`. The outage test passes when the validator reports exactly the eight failures listed above and exits with status 1.

Run `bash quality_gate.sh` to enforce 100% measured statement and branch coverage for `live_validate.py`. The script also generates HTML and JSON coverage reports.

### Deploy the live lab

From the same directory on Linux with Docker and Containerlab installed, deploy the three FRRouting routers.

```bash
sudo containerlab deploy -t topology.repro.clab.yml
sudo containerlab inspect -t topology.repro.clab.yml
```

Allow the routing sessions to establish, then run the validator.

```bash
sudo python3 live_validate.py --lab routing-repro
```

A healthy run reports `Passed: 12`, `Failed: 0` and `Overall: PASS`. The validator writes evidence to `evidence/repro/`.

The separate BGP timing script changes neighbor state on `clab-routing-lab-r2`. The deployment above uses `routing-repro`, so the timing script targets a different lab.

## Explore the three labs

- **[Baseline routing](validate.py)** checks OSPF neighbor state and exact prefixes against the expected network state in synthetic snapshots. [Sample output](results.txt)
- **[Advanced routing](advanced-routing-lab/)** compares synthetic snapshots before and after a change, checks BGP prefix minimums and generates HTML reports. The Netmiko collector uses mocks in tests. The Ansible playbook is an untested integration example. [Passing report](advanced-routing-lab/examples/pass.html) · [Regression report](advanced-routing-lab/examples/fail.html)
- **[Live routing](live-routing-lab/)** runs OSPF and eBGP on FRRouting in Docker with Containerlab. Download the [HTML dashboard](live-routing-lab/network-assurance-dashboard.html) and open it locally to review the results.

## Automated tests and coverage

GitHub Actions runs offline tests. The live router measurements come from separate Containerlab runs.

| Suite | Recorded result | Coverage scope |
|---|---|---|
| [Advanced routing](advanced-routing-lab/test-results.txt) | 24 pytest tests passed | 100% statement coverage for `routing.py` and `collect.py` |
| [Live validator](live-routing-lab/software-test-results.txt) | 4 unittest tests passed | [52 statements and 10 branches covered](live-routing-lab/coverage-results.txt) in `live_validate.py` |

[Quality gate output](live-routing-lab/quality-gate-results.txt) · [Validator workflow](.github/workflows/live-routing-tests.yml) · [Routing workflow](.github/workflows/routing-tests.yml) · [Merged pull request](https://github.com/velisala535/network-test-automation-framework/pull/1)

## Planned work

- [ ] Redundant multi-path network topology
- [ ] EVPN-VXLAN data center lab
- [ ] NETCONF and RESTCONF integration
- [ ] OpenConfig and YANG data modeling
- [ ] Streaming network telemetry
- [ ] Prometheus and Grafana observability
- [ ] Automated configuration compliance

## Author

Jayanth Velisala · [GitHub](https://github.com/velisala535) · [LinkedIn](https://www.linkedin.com/in/jayanth-velisala)
