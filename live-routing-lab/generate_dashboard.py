import re
from pathlib import Path
from html import escape
from datetime import datetime, timezone

base = Path("evidence")

files = {
    "Healthy Baseline": "healthy-results.txt",
    "BGP Failure": "negative-results.txt",
    "Post-Recovery": "recovered-results.txt"
}

runs = [
    p for p in base.glob("regression-*")
    if all((p / f).is_file() for f in files.values())
]

if not runs:
    raise SystemExit("No complete regression evidence found")

run = max(runs, key=lambda p: p.stat().st_mtime)

reports = {}

for name, filename in files.items():
    raw = (run / filename).read_text()
    checks = re.findall(
        r"^\[(PASS|FAIL)\]\s+(.+)$",
        raw,
        re.MULTILINE
    )

    if len(checks) != 12:
        raise SystemExit(f"Incomplete results: {filename}")

    reports[name] = dict(
        (label, status) for status, label in checks
    )

baseline = reports["Healthy Baseline"]

if any(set(r) != set(baseline) for r in reports.values()):
    raise SystemExit("Validation checks do not match")

cards = ""

for name, checks in reports.items():
    passed = sum(v == "PASS" for v in checks.values())
    failed = len(checks) - passed
    rate = passed / len(checks) * 100

    cards += f"""
    <div class="card">
      <h3>{escape(name)}</h3>
      <h1>{passed}/{len(checks)}</h1>
      <p>{rate:.2f}% healthy</p>
      <div class="bar">
        <div class="green" style="width:{rate}%"></div>
      </div>
      <p>{passed} passed | {failed} failed</p>
    </div>
    """

rows = ""

for label in baseline:
    rows += f"<tr><td>{escape(label)}</td>"

    for checks in reports.values():
        status = checks[label]
        css = "pass" if status == "PASS" else "fail"
        rows += f'<td class="{css}">{status}</td>'

    rows += "</tr>"

timestamp = datetime.now(timezone.utc).isoformat()

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Network Assurance Dashboard</title>
<style>
* {{box-sizing:border-box}}
body {{background:#0b1220;color:#e2e8f0;
font-family:Arial,sans-serif;padding:30px;margin:0}}
main {{max-width:1200px;margin:auto}}
h1 {{margin-bottom:8px}}
h2 {{margin-top:35px}}
p {{color:#94a3b8}}
.cards {{display:grid;
grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
gap:20px;margin:25px 0}}
.card {{background:#111c2e;padding:22px;
border:1px solid #334155;border-radius:12px}}
.card h1 {{font-size:42px;color:#38bdf8}}
.bar {{background:#ef4444;height:10px;
border-radius:8px;overflow:hidden}}
.green {{background:#22c55e;height:100%}}
table {{width:100%;border-collapse:collapse;
background:#111c2e}}
th,td {{padding:13px;text-align:left;
border-bottom:1px solid #334155}}
th {{color:#38bdf8}}
.pass {{color:#4ade80;font-weight:bold}}
.fail {{color:#f87171;font-weight:bold}}
footer {{margin-top:30px;color:#94a3b8}}
</style>
</head>
<body>
<main>
<h1>Live Network Assurance Dashboard</h1>
<p>Jayanth Velisala | Network Automation & NetDevOps</p>
<p>FRRouting | Containerlab | Docker | Python | Linux</p>

<div class="cards">{cards}</div>

<h2>Network Regression Validation Matrix</h2>
<table>
<tr>
<th>Engineering Check</th>
<th>Baseline</th>
<th>BGP Failure</th>
<th>Recovered</th>
</tr>
{rows}
</table>

<h2>Engineering Scope</h2>
<p>OSPF adjacency, eBGP peering, route redistribution,
RIB/FIB validation, fault injection and end-to-end
connectivity.</p>

<p>Red results represent unhealthy network checks
during the intentional failure scenario.</p>

<footer>
Evidence: {escape(str(run))}<br>
Generated: {timestamp}<br>
Source: Recorded live virtual-router validation results
</footer>
</main>
</body>
</html>
"""

output = Path("network-assurance-dashboard.html")
output.write_text(page, encoding="utf-8")

print("Dashboard generation: SUCCESS")
print(f"Evidence source: {run}")
print(f"Dashboard: {output.resolve()}")
