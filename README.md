# Python Network Automation | BGP & OSPF Live Network Assurance Framework

[![Engineering Dashboard](https://img.shields.io/badge/View-Engineering_Dashboard-0284C7?style=for-the-badge&logo=github&logoColor=white)](https://velisala535.github.io/network-test-automation-framework/live-routing-lab/network-assurance-dashboard.html)

### Network Engineering | NetDevOps | Infrastructure Automation | Network Reliability

![Python](https://img.shields.io/badge/Python-Automation-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-Infrastructure-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-Containerized_Lab-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![BGP](https://img.shields.io/badge/BGP-Routing-0052CC?style=for-the-badge)
![OSPF](https://img.shields.io/badge/OSPF-Routing-009688?style=for-the-badge)
![Coverage](https://img.shields.io/badge/Live_Validator_Coverage-100%25-brightgreen?style=for-the-badge)

[![Network Automation CI](https://github.com/velisala535/network-test-automation-framework/actions/workflows/routing-tests.yml/badge.svg?branch=main)](https://github.com/velisala535/network-test-automation-framework/actions/workflows/routing-tests.yml)

[![Live Network Assurance CI](https://github.com/velisala535/network-test-automation-framework/actions/workflows/live-routing-tests.yml/badge.svg?branch=main)](https://github.com/velisala535/network-test-automation-framework/actions/workflows/live-routing-tests.yml)

---

## Executive Overview

An independent, reproducible network engineering and automation framework demonstrating automated routing validation, infrastructure provisioning, network regression testing, routing policy enforcement, fault injection, recovery benchmarking, and continuous integration.

The framework combines Python-based network automation, live virtual routing infrastructure, structured network telemetry, deterministic regression testing, and automated engineering quality gates.

Designed to demonstrate practical capabilities relevant to:

- Network Engineering
- Network Automation Engineering
- Network Infrastructure Engineering
- Network Reliability Engineering
- Network Development Engineering
- Data Center Networking
- Site Reliability Engineering
- NetDevOps and Infrastructure Automation

---

## Engineering Achievements

| Engineering Metric | Verified Result |
|---|---:|
| Healthy live network validation | 12/12 PASS |
| Expected network failures detected | 8/8 |
| Post-recovery network validation | 12/12 PASS |
| Reproducible infrastructure validation | 12/12 PASS |
| Advanced routing regression tests | 24/24 PASS |
| Live validator regression tests | 4/4 PASS |
| Advanced routing statement coverage | 100% |
| Live validator statement coverage | 100% |
| Live validator measured branch coverage | 100% |
| Permanent network test fixtures | 36 |
| Virtual routers across two lab deployments | 6 |
| Observed OSPF recovery | 15.549 seconds |
| Observed BGP recovery | 2.585 seconds |
| Pull request CI checks | 6/6 PASS |
| Post-merge CI workflows | 2/2 PASS |

Recovery timings represent individual controlled lab observations, not production performance benchmarks.

---

## Network Architecture

```mermaid
flowchart LR
    R1["R1 - OSPF Router
    10.255.0.1"]

    R2["R2 - Border Router
    AS 65001
    10.255.0.2"]

    R3["R3 - BGP Router
    AS 65002
    10.255.0.3"]

    R1 <-->|OSPF Area 0| R2
    R2 <-->|eBGP| R3

    R1 --> V[Python Network Validator]
    R2 --> V
    R3 --> V

    V --> T[Regression Testing]
    T --> Q[Coverage Quality Gate]
    Q --> D[Engineering Dashboard]
```

The border router implements policy-controlled bidirectional redistribution between OSPF and BGP, including route maps and prefix filtering.

---

## Project Portfolio

### 01. Baseline Routing Validation

Offline Python-based network validation framework for post-change routing acceptance testing.

**Capabilities:**

- OSPF neighbor-state validation
- Exact-prefix routing table verification
- Required-route regression detection
- Intent-based network validation
- Automated PASS/FAIL decisions
- Deterministic exit-code handling

[View baseline validation results](results.txt)

---

### 02. Advanced Routing Automation Framework

An offline-first automation framework supporting pre-change and post-change network acceptance testing.

**Capabilities:**

- BGP session-state validation
- OSPF adjacency verification
- BGP minimum-prefix policy validation
- Pre-change and post-change comparison
- Automated regression detection
- Network recovery verification
- HTML engineering reports
- Mock-tested Netmiko SSH collection
- Example Ansible collection playbook
- Pytest-based software testing

**Recorded results:**

- 24 automated tests passed
- 105 statements covered
- 100% statement coverage across routing.py and collect.py

[Explore Advanced Routing Lab](advanced-routing-lab/)

[View Advanced Test Results](advanced-routing-lab/test-results.txt)

[View Passing Report](advanced-routing-lab/examples/pass.html)

[View Regression Report](advanced-routing-lab/examples/fail.html)

---

### 03. Live Network Assurance Lab

A reproducible, containerized routing environment implementing live OSPF and eBGP protocols using Containerlab, Docker, and FRRouting.

**Capabilities:**

- Containerized network infrastructure
- Configuration-driven network provisioning
- Infrastructure as Code
- OSPF adjacency and LSDB validation
- BGP peering and AS-path verification
- Inbound and outbound prefix filtering
- Route-map implementation
- Bidirectional protocol redistribution
- Control-plane failure detection
- Data-plane reachability verification
- Route withdrawal and restoration
- Automated BGP recovery benchmarking
- Structured JSON network telemetry
- Captured network regression fixtures
- Automated software coverage enforcement
- HTML network assurance dashboard

[Explore Live Network Assurance Lab](live-routing-lab/)

---

## Network Regression & Failure Analysis

| Network Scenario | Passed | Failed | Outcome |
|---|---:|---:|---|
| Healthy baseline | 12 | 0 | PASS |
| Intentional BGP failure | 4 | 8 | Expected failure detected |
| Post-recovery | 12 | 0 | PASS |
| Independent reproducible deployment | 12 | 0 | PASS |

The intentional failure scenario verifies whether the automation framework correctly detects:

- BGP adjacency loss
- Required route withdrawal
- Routing protocol dependencies
- End-to-end connectivity failure
- Network restoration following recovery

All eight expected failed checks were detected.

---

## Automation & CI/CD Architecture

```mermaid
flowchart LR
    A[Network Configuration] --> B[Containerlab Deployment]
    B --> C[Live Network Validation]
    C --> D[Structured Network Evidence]
    D --> E[Regression Fixtures]
    E --> F[Automated Software Tests]
    F --> G[Coverage Quality Gate]
    G --> H[GitHub Actions]
    H --> I[Engineering Artifacts]
```

### Continuous Integration

The repository implements automated GitHub Actions workflows for:

- Baseline routing validation
- Advanced BGP and OSPF regression testing
- Live validator fixture-based regression testing
- Automated Python dependency installation
- Code coverage enforcement
- Automated quality gates
- CI failure propagation
- HTML and JSON artifact generation

CI executes offline software regression tests using captured network fixtures. Live router validation is performed separately in the containerized lab.

[Live Network Assurance CI Results](https://github.com/velisala535/network-test-automation-framework/actions/runs/48749368636)

[Network Automation CI Results](https://github.com/velisala535/network-test-automation-framework/actions/runs/48749368735)

[Merged Engineering Pull Request](https://github.com/velisala535/network-test-automation-framework/pull/1)

---

## Technology Stack

| Domain | Technologies |
|---|---|
| Programming | Python, Bash |
| Routing Protocols | BGP, OSPF, TCP/IP, IPv4 |
| Network Automation | Python, Netmiko, Ansible examples |
| Infrastructure | Docker, Containerlab, FRRouting |
| Operating Systems | Linux, Ubuntu, WSL2 |
| Network Policies | Prefix Lists, Route Maps, Redistribution |
| Network Telemetry | JSON, CLI Output, ICMP |
| Software Testing | Pytest, Unittest, Mocking |
| Quality Assurance | Coverage.py, Regression Testing |
| Configuration Management | YAML, JSON, Startup Configurations |
| DevOps | Git, GitHub, GitHub Actions, CI/CD |
| Reporting | HTML Dashboards, Engineering Artifacts |

---

## Engineering Evidence

| Evidence | Link |
|---|---|
| Live network validation | [12/12 Results](live-routing-lab/live-validation-results.txt) |
| BGP recovery benchmark | [Recovery Results](live-routing-lab/bgp-recovery-results.txt) |
| Infrastructure reproducibility | [Deployment Results](live-routing-lab/reproducibility-results.txt) |
| Software regression testing | [Test Results](live-routing-lab/software-test-results.txt) |
| Code coverage | [Coverage Report](live-routing-lab/coverage-results.txt) |
| Automated quality gate | [Quality Gate](live-routing-lab/quality-gate-results.txt) |
| Network assurance dashboard | [HTML Dashboard](live-routing-lab/network-assurance-dashboard.html) |
| Captured test fixtures | [Network Fixtures](live-routing-lab/fixtures/) |
| Router configurations | [FRRouting Configurations](live-routing-lab/configs/) |
| Network topology | [Containerlab Topology](live-routing-lab/topology.repro.clab.yml) |
| CI/CD configuration | [GitHub Actions Workflow](.github/workflows/live-routing-tests.yml) |

The HTML dashboard can be downloaded and opened in a local web browser.

---

## Quick Start

### Clone the Repository

```bash
git clone https://github.com/velisala535/network-test-automation-framework.git

cd network-test-automation-framework/live-routing-lab
```

### Execute Offline Regression Tests

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements-dev.txt

python -m unittest -v test_live_validate
```

### Execute Automated Quality Gate

```bash
bash quality_gate.sh
```

Expected result:

```text
Ran 4 tests

OK

Statements: 52
Missed: 0
Branches: 10
Partial branches: 0
Coverage: 100%

QUALITY GATE: PASS
```

### Deploy Live Routing Infrastructure

Prerequisites: Linux, Docker, Containerlab, and Python.

```bash
sudo containerlab deploy -t topology.repro.clab.yml

sudo containerlab inspect -t topology.repro.clab.yml
```

Allow routing protocols to converge before executing:

```bash
sudo python3 live_validate.py --lab routing-repro
```

Expected healthy result:

```text
Total checks: 12
Passed: 12
Failed: 0
Success rate: 100.00%
Overall: PASS
```

---

## Repository Structure

```text
network-test-automation-framework/
│
├── .github/
│   └── workflows/
│
├── advanced-routing-lab/
│   ├── ansible/
│   ├── fixtures/
│   ├── examples/
│   ├── tests/
│   ├── routing.py
│   └── collect.py
│
├── live-routing-lab/
│   ├── configs/
│   ├── evidence/
│   ├── fixtures/
│   ├── ci/
│   ├── topology.clab.yml
│   ├── topology.repro.clab.yml
│   ├── live_validate.py
│   ├── test_live_validate.py
│   ├── bgp_recovery.py
│   ├── generate_dashboard.py
│   ├── quality_gate.sh
│   ├── requirements-dev.txt
│   ├── network-assurance-dashboard.html
│   └── README.md
│
├── degraded/
├── recovered/
├── neighbor-degraded/
├── intent.json
├── validate.py
├── test_validate.py
└── README.md
```

---

## Engineering Roadmap

### Completed Implementations

- [x] Python network automation framework
- [x] Advanced BGP and OSPF validation
- [x] Live virtual routing infrastructure
- [x] Policy-controlled route redistribution
- [x] Network fault injection and recovery
- [x] Automated regression testing
- [x] Statement and branch coverage quality gates
- [x] GitHub Actions CI/CD integration
- [x] Engineering dashboards

### Related Completed Projects

- [x] [Redundant Data Center Spine-Leaf Fabric](https://github.com/velisala535/data-center-fabric-automation)
- [x] [EVPN-VXLAN Multi-Tenant Fabric](https://github.com/velisala535/evpn-vxlan-fabric-automation)
- [x] [SD-WAN Migration & Failover Validation](https://github.com/velisala535/sd-wan-migration-validation)

### Future Engineering Development

- [ ] NETCONF and RESTCONF integration
- [ ] YANG and OpenConfig data modeling
- [ ] Streaming network telemetry
- [ ] Prometheus and Grafana observability
- [ ] Automated configuration drift detection
- [ ] Intent-based network automation
- [ ] Automated network configuration compliance

## Scope & Technical Integrity

This repository is an independent network engineering portfolio project.

The baseline and advanced routing labs use synthetic network snapshots. The live routing lab uses actual virtual FRRouting routers deployed in a controlled containerized environment.

The advanced Netmiko collector is mock-tested, and the Ansible playbook is an unexecuted integration example.

Coverage metrics apply to the specifically tested Python modules, not the entire repository.

The linear routing topology demonstrates network failure detection and restoration rather than redundant-path high availability.

No production infrastructure or customer performance claims are made.

---

## Author

### Jayanth Velisala

Network Engineering | Network Automation | Infrastructure Automation | NetDevOps | Network Reliability

- GitHub: https://github.com/velisala535
- LinkedIn: https://www.linkedin.com/in/jayanth-velisala

---

**Building reproducible, automated, validated, and reliable network infrastructure through software-driven engineering.**
