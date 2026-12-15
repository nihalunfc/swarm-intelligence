"""Compute and cost table of the formal study from the GitHub Actions job logs (needs `gh`).

    python experiments/formal/compute_table.py 48236478023 48236555235

Writes results/formal/compute.md and .json: per experiment label, the number of jobs, total and mean
job-minutes (runner wall time, including installation), and the training wall time recorded in each
seed's manifest.json. Hardware: GitHub-hosted ubuntu-latest runners (4 vCPU, no GPU).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "formal"


def jobs(run_id: str) -> list[dict]:
    out, page = [], 1
    while True:
        raw = subprocess.run(["gh", "api", f"repos/nihalunfc/swarm-intelligence/actions/runs/{run_id}/jobs"
                              f"?per_page=100&page={page}"], capture_output=True, text=True, check=True).stdout
        got = json.loads(raw)["jobs"]
        out += got
        if len(got) < 100:
            return out
        page += 1


def minutes(j: dict) -> float:
    if not j.get("started_at") or not j.get("completed_at"):
        return 0.0
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
    return max(0.0, (f(j["completed_at"]) - f(j["started_at"])).total_seconds() / 60)


def main(run_ids: list[str]) -> None:
    by = defaultdict(lambda: {"jobs": 0, "job_minutes": 0.0, "failed": 0})
    total = 0.0
    for rid in run_ids:
        for j in jobs(rid):
            if j.get("conclusion") == "skipped":
                continue
            m = re.match(r"(.+) seed \d+$", j["name"])
            label = m.group(1) if m else j["name"].split(" ")[0]
            b = by[label]
            b["jobs"] += 1
            b["job_minutes"] += minutes(j)
            b["failed"] += j.get("conclusion") not in ("success", "skipped")
            total += minutes(j)
    for label, b in by.items():
        secs = [json.loads(p.read_text()).get("seconds", 0.0)
                for p in (REPO / "results" / "runs" / label).glob("seed-*/manifest.json")]
        b["train_minutes_per_seed"] = sum(secs) / len(secs) / 60 if secs else None
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "compute.json").write_text(json.dumps({"runs": run_ids, "total_job_minutes": total, "by_label": by},
                                                 indent=1) + "\n")
    lines = ["# Compute used by the formal study", "",
             f"GitHub Actions runs {', '.join(run_ids)}; GitHub-hosted ubuntu-latest runners (4 vCPU, no GPU). "
             "Job-minutes are runner wall time including installation; training minutes are from each seed's "
             "manifest.json.", "", "| experiment | jobs | job-minutes | training minutes per seed |",
             "| :-- | --: | --: | --: |"]
    for label, b in sorted(by.items()):
        t = f"{b['train_minutes_per_seed']:.1f}" if b["train_minutes_per_seed"] else "–"
        lines.append(f"| {label} | {b['jobs']} | {b['job_minutes']:.0f} | {t} |")
    lines += ["", f"**Total: {total:,.0f} job-minutes** ({total / 60:,.1f} runner-hours).", ""]
    (OUT / "compute.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
