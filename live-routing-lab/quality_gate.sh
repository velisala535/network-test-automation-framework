#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

echo "=== NETWORK AUTOMATION QUALITY GATE ==="

python -m coverage erase

python -m coverage run --branch \
  --include="*/live_validate.py" \
  -m unittest -v test_live_validate

python -m coverage report -m \
  --fail-under=100 | tee coverage-results.txt

python -m coverage html

python -m coverage json -o coverage.json

echo "=== QUALITY GATE: PASS ==="
