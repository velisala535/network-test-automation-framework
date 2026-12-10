# Post-change routing validation

## What the validator caught

This offline Python lab checks two things independently: whether the expected
OSPF neighbors reached FULL state and whether the required routes are present.

| Scenario | OSPF neighbors | Required routes | Saved output |
|---|---|---|---|
| Healthy baseline | PASS | PASS | [Baseline result](results.txt) |
| Required route missing | PASS | FAIL — 10.20.0.0/24 missing | [Route test](results.txt) |
| Neighbor below FULL | FAIL — 10.0.0.1 in 2WAY | PASS | [Neighbor test](neighbor-degraded/result.txt) |

In the missing-route scenario, the route count stayed the same. Checking for
the exact required prefix caught a change that counting routes would have missed.
## Run locally

Open Command Prompt inside this lab folder and run each line separately. Python 3 is the only dependency. On Linux or macOS use `python3` instead of `py -3`.

```bat
py -3 validate.py degraded
py -3 validate.py recovered
```

## Scenario and decision
In a second test, I changed the simulated OSPF neighbor `10.0.0.1` from `FULL/DR` to `2WAY/DR`. The validator flagged that neighbor, and the required routes still passed. [View the saved test output](neighbor-degraded/result.txt).

Both neighbors stay FULL and the number of routes stays constant. A different route replaces the required prefix. The recovered fixture should pass every check. Exit codes are 0 for acceptance, 1 for a failed check and 2 for an input error. See [verified output](results.txt) for both runs.

## Inputs

- `intent.json` holds the expected state or acceptance criteria.
- `degraded/branch-a-neighbors.txt` and `recovered/branch-a-neighbors.txt` are synthetic observations.
- `degraded/branch-a-routes.txt` and `recovered/branch-a-routes.txt` are synthetic observations.

## Try a variation

Change one FULL state to 2WAY in a copy of the recovered snapshot. Predict which check will fail.

## Scope

Independent offline portfolio lab with synthetic data. The parser supports the illustrated single-line Cisco-style IPv4 OSPF output. Presence in the routing table does not prove end-to-end delivery. Results describe the lab only.
