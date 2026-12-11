# Advanced routing change validation

An independent, offline-first lab for automated OSPF and BGP acceptance checks. It extends the repository's original OSPF/required-route validator without changing that lab.

## Workflow

```mermaid
flowchart LR
    A[Pre-change snapshot] --> C[Python parser and policy checks]
    B[Post-change snapshot] --> C
    D[Expected routing policy] --> C
    C --> E[PASS / FAIL and regression detection]
    E --> F[HTML report]
```

## Quick start (Windows Command Prompt)

From this directory:

```bat
py -3 routing.py --intent fixtures/intent.json --before fixtures/before.json --after fixtures/after-pass.json --report reports/pass.html
py -3 routing.py --intent fixtures/intent.json --before fixtures/before.json --after fixtures/after-fail.json --report reports/fail.html
```

The validator requires only Python 3. On Linux/macOS use `python3` instead of `py -3`. Open the generated HTML files in your browser. The negative scenario intentionally returns exit code 1; this is correct behavior.

| Scenario | OSPF checks | BGP checks | Post-change outcome |
|---|---|---|---|
| Compliant | 2/2 | 2/2 | 4 passed, 0 failed |
| Regressions | 1/2 | 0/2 | 1 passed, 3 failed |

The degraded scenario contains an OSPF neighbor in 2WAY, a BGP neighbor in Active, and an established BGP session with insufficient received prefixes. In the compliant scenario, one BGP prefix count decreases from 8 to 6 but remains above its policy minimum of 5. A count change alone is not a failure.

[Passing report](examples/pass.html) · [Regression report](examples/fail.html) · [Latest test results — 24 passed](test-results.txt)

Exit codes: `0` all post-change checks pass; `1` at least one fails; `2` malformed/missing input or report write failure. Before and after observations are compared against the same explicit policy. A regression means a previously passing check fails; recovery means the opposite.

## Automated tests and coverage

```bat
py -3 -m pip install -r requirements-dev.txt
py -3 -m pytest -q --cov=routing --cov=collect --cov-report=term-missing --cov-fail-under=100
```

The tests cover healthy and degraded snapshots, recovery, missing device, malformed output, invalid policy, safe HTML escaping, CLI exit codes and mocked SSH collection. The optional GitHub Actions workflow at the repository root runs this suite and generates sample reports as artifacts after it is installed. The original lab and its CI remain separate.

## Optional: collect from an authorized Cisco IOS lab

The offline demo requires no router or SSH credentials. To collect real observations, use an authorized virtual or physical Cisco IOS lab device with SSH enabled and its verified host key in your system known_hosts file.

```bat
py -3 -m pip install -r requirements-ssh.txt
py -3 collect.py --host 192.0.2.10 --username labuser --name branch-a --output reports/before-device.json
```

Replace the example IP with your own lab device address. Create the `reports` directory first. The collector prompts for a password, enforces known host keys and issues only `show ip ospf neighbor` and `show ip bgp summary`. Repeat after an approved change, saving a different filename. Match the intent to your actual lab. Do not publish credentials or real network snapshots.

## Optional: Ansible collection (Linux/WSL control node)

Install Ansible and the required collections. Copy `ansible/inventory.example.yml` to `ansible/inventory.local.yml` and replace the example IP and username. Configure verified SSH host keys and authorized credentials (prompt or Ansible Vault). Do not disable host-key checking.

```bash
ansible-galaxy collection install -r ansible/requirements.yml
ansible-playbook -i ansible/inventory.local.yml ansible/collect.yml --ask-pass
```

The playbook collects the two read-only commands and writes one JSON snapshot per device to the control host. Move/rename each snapshot before collecting another. The example intent targets one device; for multiple devices combine the top-level device objects into one JSON mapping for each phase. No configuration changes are made.

## Scope and limitations

The included snapshots are synthetic Cisco IOS-style IPv4 command output; the parsers support the illustrated table layout, not all vendor/IOS variants. A numeric BGP State/PfxRcd value indicates an established session in this layout; a minimum prefix count does not verify exact prefixes or reachability. OSPF FULL is required only for peers designated by intent, not every possible OSPF neighbor. The original lab handles exact required-route validation separately. Neither lab proves data-plane forwarding or production deployment success. The Netmiko adapter is mock-tested only; the Ansible playbook is an example and has not been executed against a device. Report provenance must be confirmed independently. No employment or production performance claims are made.
