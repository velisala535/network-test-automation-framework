# Live Network Assurance & Routing Automation Lab

A reproducible, containerized network engineering lab
demonstrating live routing protocols, automated network
validation, fault injection, recovery benchmarking,
routing policy enforcement and CI quality gates.

## Technology Stack

- Python 3.14
- Linux / Ubuntu / WSL2
- Docker
- Containerlab
- FRRouting 10.7.1
- OSPF and eBGP
- JSON-based network telemetry
- Python Unittest and Mocking
- Coverage.py
- Bash and YAML
- GitHub Actions

## Network Architecture

```mermaid
flowchart LR
    R1["R1 | OSPF<br/>10.255.0.1"]
    R2["R2 | AS 65001<br/>10.255.0.2"]
    R3["R3 | AS 65002<br/>10.255.0.3"]

    R1 <-->|OSPF Area 0| R2
    R2 <-->|eBGP| R3
```

R2 performs policy-controlled bidirectional route
redistribution between OSPF and BGP.

## IP Addressing

| Router | Interface | IP Address |
|---|---|---|
| R1 | eth1 | 10.0.12.1/30 |
| R1 | lo | 10.255.0.1/32 |
| R2 | eth1 | 10.0.12.2/30 |
| R2 | eth2 | 10.0.23.1/30 |
| R2 | lo | 10.255.0.2/32 |
| R3 | eth1 | 10.0.23.2/30 |
| R3 | lo | 10.255.0.3/32 |

## Engineering Capabilities

- OSPF adjacency and LSDB validation
- eBGP session establishment
- BGP AS-path and prefix verification
- Inbound and outbound prefix filtering
- Policy-controlled route redistribution
- Route-map implementation
- Control-plane failure detection
- Data-plane reachability validation
- Automated fault injection and recovery
- Infrastructure as Code
- Configuration-driven network provisioning
- Multi-environment acceptance testing
- Structured JSON evidence collection
- Fixture-based software regression testing
- Automated coverage quality gates

## Verified Engineering Results

| Metric | Recorded Result |
|---|---|
| Virtual routers deployed across two labs | 6 |
| Healthy baseline validation | 12/12 |
| Expected failures detected | 8/8 |
| Post-recovery validation | 12/12 |
| Reproducible deployment | 12/12 |
| OSPF observed recovery time | 15.549 seconds |
| BGP observed recovery time | 2.585 seconds |
| Offline regression tests | 4/4 |
| Validator statement coverage | 100% |
| Validator measured branch coverage | 100% |
| Statements covered | 52/52 |
| Branches covered | 10/10 |
| Permanent fixture files | 36 |
| Local quality gate | PASS |
| Local portability test | PASS |

Recovery measurements represent individual controlled
lab observations, not production performance benchmarks.

## Network Regression Testing

| Scenario | Passed | Failed |
|---|---|---|
| Healthy baseline | 12 | 0 |
| Intentional BGP failure | 4 | 8 |
| Post-recovery | 12 | 0 |
| Reproducible deployment | 12 | 0 |

The negative scenario intentionally interrupts the BGP
session to verify route withdrawal, protocol dependency
detection and loss of end-to-end connectivity.

All eight expected failed checks were detected.

## Reproduce the Network

Prerequisites: Linux, Docker, Containerlab and Python.

Deploy using the saved startup configurations:

```bash
sudo containerlab deploy -t topology.repro.clab.yml
```

Inspect the deployed infrastructure:

```bash
sudo containerlab inspect -t topology.repro.clab.yml
```

Allow routing protocols to converge, then execute:

```bash
sudo python3 live_validate.py --lab routing-repro
```

Expected healthy result: 12 of 12 checks passing.

## Offline Software Testing

Docker and running routers are not required for these
fixture-based software regression tests.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest -v test_live_validate
```

Execute the automated quality gate:

```bash
bash quality_gate.sh
```

The quality gate enforces 100% measured coverage
for live_validate.py.

## Engineering Evidence

- [Network assurance dashboard](network-assurance-dashboard.html)
- [Live validation results](live-validation-results.txt)
- [BGP recovery results](bgp-recovery-results.txt)
- [Reproducibility results](reproducibility-results.txt)
- [Software test results](software-test-results.txt)
- [Coverage results](coverage-results.txt)
- [Quality gate results](quality-gate-results.txt)
- [Recorded regression fixtures](fixtures/)
- [Router configurations](configs/)

Generate the dashboard from the saved regression evidence:

```bash
python3 generate_dashboard.py
```

Open network-assurance-dashboard.html in a browser.

## Continuous Integration

The prepared GitHub Actions workflow includes:

- Automated Python environment setup
- Pinned testing dependencies
- Deterministic regression tests
- Coverage threshold enforcement
- CI failure propagation
- HTML and JSON report artifacts

Remote GitHub Actions execution is pending verification.

## Project Structure

```text
live-routing-lab/
├── configs/
├── evidence/
├── fixtures/
│   ├── healthy/
│   ├── bgp-down/
│   ├── recovered/
│   └── repro/
├── ci/
├── topology.clab.yml
├── topology.repro.clab.yml
├── live_validate.py
├── test_live_validate.py
├── bgp_recovery.py
├── generate_dashboard.py
├── quality_gate.sh
├── requirements-dev.txt
├── network-assurance-dashboard.html
├── coverage-results.txt
└── README.md
```

## Scope and Limitations

This is a personal network engineering lab using live
virtual routers, not production customer infrastructure.

Code coverage applies specifically to live_validate.py.
Offline tests use captured network fixtures and mocked
subprocess responses.

The linear topology demonstrates failure and restoration,
not redundant-path high availability.

The OSPF recovery measurement was recorded during an
interactive test. A standalone OSPF recovery script is
not currently included.

## Author

Jayanth Velisala

Network Engineering | Network Automation | NetDevOps |
Infrastructure Automation | Network Assurance

