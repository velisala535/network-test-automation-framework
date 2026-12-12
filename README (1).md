# Network Test Automation Framework

I built a Python tool that checks whether traffic can cross a network after a routing change. I tested it with three virtual routers using Docker, Containerlab and FRRouting.

**One outage caused eight checks to fail. After I restored the connection, all 12 checks passed.**

| Lab stage | Checks passed | Could R1 and R3 reach each other? |
|---|---:|---|
| Before the outage | 12 of 12 | Yes |
| During the outage | 4 of 12 | No |
| After recovery | 12 of 12 | Yes, in both directions |

[Python code](live-routing-lab/live_validate.py) · [Test results](live-routing-lab/software-test-results.txt) · [Lab setup](live-routing-lab/README.md)

## Why did four checks still pass?

```mermaid
flowchart LR
    R1["R1"] <-->|OSPF| R2["R2"]
    R2 <-->|BGP| R3["R3"]
```

R2 sits between the other two routers. It exchanges routes with R1 using OSPF and with R3 using BGP. A route tells a router where to send traffic next.

I turned off the BGP session between R2 and R3. R1 and R2 still recognized each other as neighbors and kept their routes to each other. Those four checks passed, even though R1 could no longer reach R3.

That’s why the tool also sends **four pings in each direction** between R1 and R3. Each direction passes only if all four replies come back.

<details>
<summary><strong>See how the 12 checks work</strong></summary>

| What Python checks | Total | Failed during outage |
|---|---:|---:|
| OSPF neighbor state on R1 and R2 | 2 | 0 |
| BGP session, peer identity and route counts on R2 and R3 | 2 | 2 |
| Expected routes and next hops across all three routers | 6 | 4 |
| Ping from R1 to R3 and from R3 to R1 | 2 | 2 |

R1 and R2 lost their routes to R3. R3 lost its routes to R1 and R2. The [outage test](live-routing-lab/test_live_validate.py) checks the names of all eight failed checks, so a different set of eight failures would fail the test.

[Saved router data](live-routing-lab/fixtures/) · [Router configurations](live-routing-lab/configs/) · [Healthy output](live-routing-lab/live-validation-results.txt)

</details>

<details>
<summary><strong>What did the recovery timer measure?</strong></summary>

In [one recorded run](live-routing-lab/bgp-recovery-results.txt), **2.585 seconds** elapsed from starting the command to re-enable BGP until R2 saw the route to R3’s loopback address and received a ping reply from it. The [script](live-routing-lab/bgp_recovery.py) waits half a second between unsuccessful attempts. Command execution and polling contribute to the elapsed time.

The timer covers R2 to R3. The separate 12-check test verifies connectivity across the full path from R1 to R3.

The [lab notes](live-routing-lab/README.md) report 15.549 seconds for a separate interactive OSPF test. The two measurements used different methods. They cannot establish which protocol recovers faster or predict uptime. This lab has only one path between the endpoints.

</details>

## Try it yourself

Replay four saved scenarios with Python 3. You can run these tests without starting any routers.

```bash
git clone https://github.com/velisala535/network-test-automation-framework.git
cd network-test-automation-framework/live-routing-lab
python3 -m unittest -v test_live_validate
```

Expect `Ran 4 tests` and `OK`. Each test checks a scenario. The outage test passes when the tool correctly identifies what broke.

<details>
<summary><strong>Run the live lab or check code coverage</strong></summary>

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

### Code coverage

From the same directory, run these commands in Bash.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
bash quality_gate.sh
```

GitHub Actions replays saved data offline. The [coverage report](live-routing-lab/coverage-results.txt) covers all 52 statements and 10 measured branches in `live_validate.py`.

[Validator workflow](.github/workflows/live-routing-tests.yml) · [Routing workflow](.github/workflows/routing-tests.yml) · [HTML dashboard](live-routing-lab/network-assurance-dashboard.html)

</details>

## More routing examples

- [Baseline checks](validate.py) verify OSPF neighbors and required routes in sample data.
- [Advanced routing lab](advanced-routing-lab/) compares network snapshots before and after a change. Its [test report](advanced-routing-lab/test-results.txt) records 24 passing tests.

<details>\n<summary>Planned work</summary>\n

- [ ] Redundant multi-path network topology
- [ ] EVPN-VXLAN data center lab
- [ ] NETCONF and RESTCONF integration
- [ ] OpenConfig and YANG data modeling
- [ ] Streaming network telemetry
- [ ] Prometheus and Grafana observability
- [ ] Automated configuration compliance

</details>\n\n## Author

Jayanth Velisala · [GitHub](https://github.com/velisala535) · [LinkedIn](https://www.linkedin.com/in/jayanth-velisala)
