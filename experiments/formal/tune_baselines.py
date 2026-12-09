"""Tune every grid rule's settings on the validation split only (pre-registration, section 3).

    PYTHONPATH=core:. python experiments/formal/tune_baselines.py configs/formal/ercot.yaml

Score per setting: mean over validation episodes of
    spread cut (%) + 100 * mean daily peak cut / fleet power,
so both primary metrics count, on comparable scales. The best setting of each rule is written to
results/formal/tuning-<label>.json and .md; copy it into the config's ``env.rule_params`` before any
test run. The baseline with the highest validation score is the "best baseline" of H1/H2.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[2]


def main(path: str) -> dict:
    import apps.energy as A
    from apps.energy.baselines import TUNING_GRID
    from swarm.trainer import evaluate_episodes

    cfg = yaml.safe_load(Path(path).read_text())
    label = cfg.get("label") or Path(path).stem
    env_cfg = dict(cfg["env"])
    env_cfg.pop("rule_params", None)
    episodes, seed = int(cfg["eval"].get("val_episodes", 12)), int(cfg["eval"].get("val_seed", 5000))
    fleet = float(env_cfg["n_agents"]) * float(env_cfg["max_rate_mw"])
    out = {"config": path, "score": "spread cut % + 100 * daily peak cut / fleet MW (validation)", "rules": {}}
    for name, (key, grid) in TUNING_GRID.items():
        rows = []
        for params in grid:
            ec = {**env_cfg, "rule_params": {key: params}}
            eps = evaluate_episodes(A, ec, A.BASELINES[name], episodes, seed, "val")
            spread = float(np.mean([e["std_reduction_pct"] for e in eps]))
            peak = float(np.mean([e["daily_peak_cut_mw"] for e in eps]))
            rows.append({"params": params, "spread_cut_pct": spread, "daily_peak_cut_mw": peak,
                         "score": spread + 100 * peak / fleet})
            print(f"{name} {params}: spread {spread:.2f}%, daily peak cut {peak:.0f} MW", flush=True)
        best = max(rows, key=lambda r: r["score"])
        out["rules"][name] = {"key": key, "best": best, "all": rows}
    out["best_baseline"] = max(out["rules"], key=lambda k: out["rules"][k]["best"]["score"])
    out["rule_params"] = {v["key"]: v["best"]["params"] for v in out["rules"].values()}
    dest = REPO / "results" / "formal"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"tuning-{label}.json").write_text(json.dumps(out, indent=1) + "\n")
    md = [f"# Baseline tuning on validation: {label}", "", f"Config `{path}`. Score: {out['score']}.", "",
          "| rule | setting | spread cut % | daily peak cut MW | score |", "| :-- | :-- | --: | --: | --: |"]
    for name, v in out["rules"].items():
        for r in v["all"]:
            mark = " **(chosen)**" if r is v["best"] else ""
            md.append(f"| {name} | `{json.dumps(r['params'])}`{mark} | {r['spread_cut_pct']:.2f} | "
                      f"{r['daily_peak_cut_mw']:.0f} | {r['score']:.2f} |")
    md += ["", f"Best baseline on validation: **{out['best_baseline']}**.", "",
           "`env.rule_params` for the config:", "", "```yaml", yaml.safe_dump({"rule_params": out["rule_params"]},
                                                                               sort_keys=False).strip(), "```", ""]
    (dest / f"tuning-{label}.md").write_text("\n".join(md))
    print(json.dumps({"best_baseline": out["best_baseline"], "rule_params": out["rule_params"]}, indent=1))
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
