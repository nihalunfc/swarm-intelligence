"""Test every pre-registered hypothesis (docs/formal-study/PREREGISTRATION.md, section 4).

    PYTHONPATH=core:. python experiments/formal/analyze.py

Reads the per-seed episodes in results/runs/<label>/ (and the hybrid scale tests and robustness re-tests
saved there), applies the fixed tests (hierarchical bootstrap, 10,000 resamples; Holm within families
F1-F4) and writes results/formal/hypotheses.md and .json. A hypothesis whose runs are missing is
reported as pending, never skipped silently.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from swarm.stats import hierarchical_bootstrap, holm, paired_test, variant_test

REPO = Path(__file__).resolve().parents[2]
RUNS = REPO / "results" / "runs"
OUT = REPO / "results" / "formal"
R = 10_000
SWARM = "swarm (trained)"
PRIMARY = ["std_reduction_pct", "daily_peak_cut_mw"]
SECONDARY = ["peak_reduction_mw", "top50_cut_mw", "cycles"]
ABLATIONS = {
    "formal-2020-independent": "(a) independent learners instead of VDN",
    "formal-2020-agent-id": "(b) agent id added",
    "formal-2020-no-weather": "(c) no weather inputs",
    "formal-2020-no-calendar": "(d) no calendar inputs",
    "formal-2020-no-swarm-soc": "(e) no swarm-average charge input",
    "formal-2020-small-net": "(f) network [64]",
    "formal-2020-large-net": "(g) network [256, 256]",
    "formal-2020-own-reward": "(h) per-battery difference reward (independent learners)",
}


def seeds(label: str) -> list[dict]:
    d = RUNS / label
    return [json.loads(p.read_text()) | {"dir": p.parent}
            for p in sorted(d.glob("seed-*/episodes.json"), key=lambda p: int(p.parent.name.split("-")[1]))]


def mat(runs: list[dict], policy: str, metric: str) -> np.ndarray:
    return np.array([[e.get(metric, np.nan) for e in r["policies"][policy]] for r in runs], float)


def ci(x) -> list[float]:
    return list(hierarchical_bootstrap(np.atleast_2d(x), resamples=R))


def fmt(m, lo, hi, d=2) -> str:
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def fp(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.3f}"


# ----------------------------------------------------------------------------------------- grids

def grid(label: str, tuning: str) -> dict | None:
    runs = seeds(label)
    if not runs:
        return None
    best = json.loads((OUT / f"tuning-{tuning}.json").read_text())["best_baseline"]
    pols = [p for p in runs[0]["policies"] if p != SWARM]
    out = {"label": label, "seeds": len(runs), "episodes": len(runs[0]["policies"][SWARM]),
           "best_baseline": best, "policies": {}, "vs": {}}
    for m in PRIMARY + SECONDARY:
        out["policies"].setdefault(SWARM, {})[m] = ci(mat(runs, SWARM, m))
        for p in pols:
            x = mat(runs[:1], p, m)
            if not np.isnan(x).any():
                out["policies"].setdefault(p, {})[m] = ci(x)
        for p in pols:
            if p.startswith("optimum") or p == "no battery":
                continue
            t = paired_test(mat(runs, SWARM, m), mat(runs[:1], p, m)[0], resamples=R)
            out["vs"].setdefault(p, {})[m] = t
    # Per test year (episodes 0-11 and 12-23), primary metrics vs the best baseline.
    n = out["episodes"]
    if n == 24:
        out["by_year"] = {}
        for k, yr in enumerate(("year 1", "year 2")):
            sl = slice(12 * k, 12 * k + 12)
            out["by_year"][yr] = {m: paired_test(mat(runs, SWARM, m)[:, sl], mat(runs[:1], best, m)[0][sl],
                                                 resamples=R) for m in PRIMARY}
    return out


def family_primary(g: dict) -> list[dict]:
    return [{"test": f"{g['label']}: swarm - {g['best_baseline']}, {m}", **g["vs"][g["best_baseline"]][m]}
            for m in PRIMARY]


# ----------------------------------------------------------------------------------------- wildfire

def best_val_score(path: Path) -> float:
    """Best validation score of one seed (spread cut % + 100 x daily peak cut / fleet MW)."""
    h = pd.read_csv(path)
    if "val_score" not in h:
        env = yaml.safe_load((path.parent / "config.yaml").read_text())["env"]
        h["val_score"] = h["std_reduction_pct"] + 100 * h["daily_peak_cut_mw"] / (env["n_agents"] * env["max_rate_mw"])
    return float(h["val_score"].max())


def hybrid_cells(label: str) -> dict | None:
    """(policy, n, noise) -> (seeds, episodes) matrix from each seed's hybrid-scale.json."""
    files = sorted((RUNS / label).glob("seed-*/hybrid-scale.json"))
    if not files:
        return None
    cells: dict = {}
    for k, f in enumerate(files):
        for e in json.loads(f.read_text())["episodes"]:
            key = ("swarm" if e["policy"] == "swarm" else e["policy"], e.get("gate", "-"), e["n"], e["noise"])
            if e["policy"] != "swarm" and k > 0:
                continue  # rules do not depend on the training seed
            cells.setdefault(key, []).append(e["values"])
    return {k: np.array(v, float) for k, v in cells.items()}


def robustness_cells(label: str) -> dict | None:
    f = REPO / "results" / f"robustness-{label}.json"
    if not f.exists():
        return None
    out = {}
    for sc in json.loads(f.read_text())["scenarios"]:
        for pol, rows in sc["policies"].items():
            arr = np.array([[e["forest_saved_pct"] for e in seed] for seed in rows], float) \
                if rows and isinstance(rows[0], list) else np.array([[e["forest_saved_pct"] for e in rows]], float)
            out[(pol, sc["name"])] = arr
    return out


def main() -> dict:
    res: dict = {"families": {}, "hypotheses": {}}
    lines = ["# Formal study: pre-registered hypotheses", "",
             "Generated by `experiments/formal/analyze.py` from `results/runs/`. Tests and families are fixed in "
             "[PREREGISTRATION.md](../../docs/formal-study/PREREGISTRATION.md). Mean [95% hierarchical bootstrap "
             f"interval, {R:,} resamples over training seeds and the shared test episodes]. p: two-sided bootstrap; "
             "p (Holm): adjusted within the family.", ""]

    # ---- H1, H2 (F1, F2)
    for h, label, tuning, fam in (("H1", "formal-ercot", "formal-ercot", "F1"),
                                  ("H2", "formal-ontario", "formal-ontario", "F2")):
        g = grid(label, tuning)
        if g is None:
            res["hypotheses"][h] = {"status": "pending"}
            lines += [f"## {h}: pending (no runs in results/runs/{label})", ""]
            continue
        tests = family_primary(g)
        for t, a in zip(tests, holm([t["p_value"] for t in tests])):
            t["p_holm"] = a
        ok = all(t["p_holm"] < 0.05 and t["diff"] > 0 for t in tests)
        res["families"][fam] = tests
        res["hypotheses"][h] = {"status": "pass" if ok else "fail", "grid": g}
        lines += [f"## {h} ({label}): {'PASS' if ok else 'FAIL'}", "",
                  f"{g['seeds']} seeds x {g['episodes']} monthly test episodes. Best baseline on validation: "
                  f"**{g['best_baseline']}**.", "",
                  "| policy | " + " | ".join(PRIMARY + SECONDARY) + " |", "| :-- |" + " --: |" * 5]
        for p, ms in g["policies"].items():
            lines.append(f"| {p} | " + " | ".join(fmt(*ms[m], 1) if m in ms else "–" for m in PRIMARY + SECONDARY)
                         + " |")
        lines += ["", "| test | difference | p | p (Holm) |", "| :-- | --: | --: | --: |"]
        for t in tests:
            lines.append(f"| {t['test']} | {fmt(t['diff'], t['diff_lo'], t['diff_hi'])} | {fp(t['p_value'])} | "
                         f"{fp(t['p_holm'])} |")
        lines += ["", "Swarm minus every other baseline (unadjusted, descriptive):", "",
                  "| baseline | " + " | ".join(PRIMARY) + " |", "| :-- | --: | --: |"]
        for p, ms in g["vs"].items():
            lines.append(f"| {p} | " + " | ".join(f"{fmt(ms[m]['diff'], ms[m]['diff_lo'], ms[m]['diff_hi'])}, "
                                                 f"p={fp(ms[m]['p_value'])}" for m in PRIMARY) + " |")
        if "by_year" in g:
            lines += ["", "By test year, swarm minus the best baseline:", "", "| year | " + " | ".join(PRIMARY) + " |",
                      "| :-- | --: | --: |"]
            for yr, ms in g["by_year"].items():
                lines.append(f"| {yr} | " + " | ".join(f"{fmt(ms[m]['diff'], ms[m]['diff_lo'], ms[m]['diff_hi'])}"
                                                        for m in PRIMARY) + " |")
        lines.append("")

    # ---- H3
    runs = seeds("formal-2020-openmeteo")
    if runs:
        x = mat(runs, SWARM, "std_reduction_pct")
        m, lo, hi = ci(x)
        d = [m - 10.79, lo - 10.79, hi - 10.79]
        ok = -1.0 <= d[1] and d[2] <= 1.0
        res["hypotheses"]["H3"] = {"status": "pass" if ok else "fail", "spread": [m, lo, hi], "minus_published": d}
        lines += [f"## H3 (2020 with Open-Meteo weather): {'PASS' if ok else 'FAIL'}", "",
                  f"Swarm spread cut {fmt(m, lo, hi)}% ({len(runs)} seeds) against the published 10.79%: "
                  f"difference {fmt(*d)} (pass if inside [-1, 1]).", ""]
        for p in runs[0]["policies"]:
            if p != SWARM:
                lines.append(f"- {p}: {mat(runs[:1], p, 'std_reduction_pct')[0, 0]:.2f}%")
        lines.append("")
    else:
        res["hypotheses"]["H3"] = {"status": "pending"}
        lines += ["## H3: pending", ""]

    # ---- H4 (estimate only)
    a, b = seeds("formal-ercot-oracle"), seeds("formal-ercot")
    if a and b:
        best = json.loads((OUT / "tuning-formal-ercot.json").read_text())["best_baseline"]
        best_o = json.loads((OUT / "tuning-formal-ercot-oracle.json").read_text())["best_baseline"]
        sw = variant_test(mat(a, SWARM, "std_reduction_pct"), mat(b, SWARM, "std_reduction_pct"), resamples=R)
        rule = mat(a[:1], best_o, "std_reduction_pct")[0] - mat(b[:1], best, "std_reduction_pct")[0]
        res["hypotheses"]["H4"] = {"status": "estimate", "swarm_oracle_minus_forecast": sw,
                                   "rule_oracle_minus_forecast": float(rule.mean())}
        lines += ["## H4 (effect of the oracle flat level, ERCOT): estimate", "",
                  f"Swarm spread cut, oracle minus forecast level: {fmt(sw['diff'], sw['diff_lo'], sw['diff_hi'])} "
                  f"points. Best rule ({best_o} / {best}): {rule.mean():+.2f} points.", ""]
    else:
        res["hypotheses"]["H4"] = {"status": "pending"}
        lines += ["## H4: pending", ""]

    # ---- H5, H6 (F3)
    f3, notes = [], []
    hyb, rob, large = hybrid_cells("formal-wildfire-hybrid"), robustness_cells("formal-wildfire-residual"), \
        hybrid_cells("formal-wildfire-large")
    if hyb:
        for noise in (0.1, 0.3):
            for gate in ("on", "off"):
                sw, rl = hyb.get(("swarm", gate, 6, noise)), hyb.get(("obsrule", "-", 6, noise))
                if sw is not None and rl is not None:
                    f3.append({"test": f"H5 hybrid (gate {gate}) - rule from observations, 6 drones, noise {noise}",
                               "h": "H5", **paired_test(sw, rl[0], resamples=R)})
    if rob:
        for noise in ("sensor noise 0.1", "sensor noise 0.3"):
            sw, rl = rob.get((SWARM, noise)), rob.get(("nearest-fire rule (from observations)", noise))
            if sw is not None and rl is not None:
                f3.append({"test": f"H5 residual swarm - rule from observations, {noise}", "h": "H5",
                           **paired_test(sw, rl[0], resamples=R)})
    if large:
        sw, rl = large.get(("swarm", "on", 1000, 0.0)), large.get(("rule", "-", 1000, 0.0))
        if sw is not None and rl is not None:
            f3.append({"test": "H6 large-forest gated hybrid - nearest-fire rule, 1,000 drones", "h": "H6",
                       **paired_test(sw, rl[0], resamples=R)})
    if f3:
        for t, a_ in zip(f3, holm([t["p_value"] for t in f3])):
            t["p_holm"] = a_
        res["families"]["F3"] = f3
        h5 = [t for t in f3 if t["h"] == "H5"]
        h6 = [t for t in f3 if t["h"] == "H6"]
        if h5:
            res["hypotheses"]["H5"] = {"status": "pass" if all(not (t["p_holm"] < 0.05 and t["diff"] > 0)
                                                               for t in h5) else "fail"}
        if h6:
            res["hypotheses"]["H6"] = {"status": "pass" if h6[0]["p_holm"] < 0.05 and h6[0]["diff"] > 0 else "fail"}
        lines += ["## H5 and H6 (family F3, forest saved %)", "",
                  f"H5 (learned swarm not better than the rule from observations under noise): "
                  f"**{res['hypotheses'].get('H5', {}).get('status', 'pending').upper()}**. "
                  f"H6 (large-forest hybrid beats the rule at 1,000 drones): "
                  f"**{res['hypotheses'].get('H6', {}).get('status', 'pending').upper()}**.", "",
                  "| test | difference (points) | p | p (Holm) |", "| :-- | --: | --: | --: |"]
        for t in f3:
            lines.append(f"| {t['test']} | {fmt(t['diff'], t['diff_lo'], t['diff_hi'], 1)} | {fp(t['p_value'])} | "
                         f"{fp(t['p_holm'])} |")
        lines.append("")
        for name, cells in (("6-drone hybrid", hyb), ("large-forest hybrid", large)):
            if not cells:
                continue
            sizes = sorted({k[2] for k in cells})
            lines += [f"Forest saved %, {name}, by swarm size and sensor noise:", "",
                      "| policy | noise | " + " | ".join(f"{n:,}" for n in sizes) + " |",
                      "| :-- | --: |" + " --: |" * len(sizes)]
            for pol, gate in (("rule", "-"), ("obsrule", "-"), ("swarm", "on"), ("swarm", "off")):
                for noise in sorted({k[3] for k in cells}):
                    row = [cells.get((pol, gate, n, noise)) for n in sizes]
                    if all(r is None for r in row):
                        continue
                    name_ = {"rule": "nearest-fire rule (true state)", "obsrule": "rule from observations",
                             "swarm": f"hybrid, gate {gate}"}[pol]
                    lines.append(f"| {name_} | {noise} | " + " | ".join(fmt(*ci(r), 1) if r is not None else "–"
                                                                       for r in row) + " |")
            lines.append("")
    for h in ("H5", "H6"):
        res["hypotheses"].setdefault(h, {"status": "pending"})
    lines += notes

    # ---- Exploratory (not pre-registered): learned swarms that do NOT see the rule's suggestion.
    # The residual and hybrid swarms receive the rule's suggestion computed from the true state, so under
    # sensor noise they keep a noise-free copy of the rule; their H5 comparison is not sensor-fair.
    # Plain DQN, imitation-then-RL and MAPPO see only their own (noisy) inputs, like the rule from
    # observations. Same 50 test fires and the same noise draws for every policy.
    if rob:
        expl = []
        for label, name in (("wildfire", "DQN from scratch"), ("wildfire-imitate", "imitation, then RL"),
                            ("wildfire-mappo", "MAPPO")):
            other = robustness_cells(label)
            if not other:
                continue
            for noise in ("normal", "sensor noise 0.1", "sensor noise 0.3"):
                sw, rl = other.get((SWARM, noise)), rob.get(("nearest-fire rule (from observations)", noise))
                if sw is not None and rl is not None and sw.shape[1] == rl.shape[1]:
                    expl.append({"test": f"{name} - rule from observations, {noise}", "seeds": sw.shape[0],
                                 "swarm": ci(sw), "rule": ci(rl), **paired_test(sw, rl[0], resamples=R)})
        if expl:
            res["exploratory_sensor_fair"] = expl
            lines += ["## Exploratory: sensor-fair comparison without rule access (not pre-registered)", "",
                      "The residual and hybrid swarms of H5 read the rule's suggestion computed from the true state, "
                      "so under noise they keep a clean copy of the rule. The learned swarms below see only their own "
                      "noisy inputs, exactly like the rule from observations (50 test fires, same noise draws).", "",
                      "| comparison | seeds | swarm | rule | difference | p |", "| :-- | --: | --: | --: | --: | --: |"]
            for t in expl:
                lines.append(f"| {t['test']} | {t['seeds']} | {fmt(*t['swarm'], 1)} | {fmt(*t['rule'], 1)} | "
                             f"{fmt(t['diff'], t['diff_lo'], t['diff_hi'], 1)} | {fp(t['p_value'])} |")
            lines.append("")

    # ---- H7 (F4)
    base = seeds("formal-2020")
    f4 = []
    if base:
        b = mat(base, SWARM, "std_reduction_pct")
        for label, name in ABLATIONS.items():
            r = seeds(label)
            if r:
                f4.append({"test": name, "label": label, **variant_test(mat(r, SWARM, "std_reduction_pct"), b,
                                                                        resamples=R)})
        if f4:
            for t, a_ in zip(f4, holm([t["p_value"] for t in f4])):
                t["p_holm"] = a_
                t["lowers"] = bool(t["p_holm"] < 0.05 and t["diff"] < 0)
            res["families"]["F4"] = f4
            res["hypotheses"]["H7"] = {"status": "reported", "full_model": ci(b)}
            lines += ["## H7 (ablations of the 2020 grid swarm, forecast flat level; family F4)", "",
                      f"Full model spread cut {fmt(*ci(b))}% ({len(base)} seeds, 3 monthly test episodes).", "",
                      "| ablation | ablation minus full model (points) | p | p (Holm) | lowers it? |",
                      "| :-- | --: | --: | --: | :-- |"]
            for t in f4:
                lines.append(f"| {t['test']} | {fmt(t['diff'], t['diff_lo'], t['diff_hi'])} | {fp(t['p_value'])} | "
                             f"{fp(t['p_holm'])} | {'yes' if t['lowers'] else 'no'} |")
            lines.append("")
    res["hypotheses"].setdefault("H7", {"status": "pending"})

    # ---- Addendum 1 (registered 2026-12-15): H8 (F5), H9 (F6), H10
    f5, h8 = [], {}
    for grid_name, tuning in (("ercot", "formal-ercot"), ("ontario", "formal-ontario")):
        cands = {}
        for w in (10, 50):
            label = f"formal-{grid_name}-peak{w}"
            vals = [best_val_score(p_) for p_ in sorted((RUNS / label).glob("seed-*/val_history.csv"))]
            if vals:
                cands[w] = (float(np.mean(vals)), label)
        if len(cands) < 2:
            continue
        w = max(cands, key=lambda k: cands[k][0])
        g = grid(cands[w][1], tuning)
        other = grid(cands[[k for k in cands if k != w][0]][1], tuning)
        h8[grid_name] = {"weight": w, "val_scores": {k: v[0] for k, v in cands.items()}, "grid": g, "other": other}
        f5 += [{**t, "grid": grid_name} for t in family_primary(g)]
    if f5:
        for t, a_ in zip(f5, holm([t["p_value"] for t in f5])):
            t["p_holm"] = a_
        res["families"]["F5"] = f5
        ok = {gn: all(t["p_holm"] < 0.05 and t["diff"] > 0 for t in f5 if t["grid"] == gn) for gn in h8}
        res["hypotheses"]["H8"] = {"status": "pass" if ok and all(ok.values()) else "fail", "per_grid": ok,
                                   "weights": {gn: v["weight"] for gn, v in h8.items()},
                                   "val_scores": {gn: v["val_scores"] for gn, v in h8.items()}}
        res["h8_grids"] = {gn: {"weight": v["weight"], "grid": v["grid"], "other": v["other"]} for gn, v in h8.items()}
        lines += [f"## H8 (peak-aware swarm, family F5): {res['hypotheses']['H8']['status'].upper()}", ""]
        for gn, v in h8.items():
            lines += [f"**{gn}**: weight chosen on validation w={v['weight']} (mean best validation score "
                      + ", ".join(f"w={k}: {sc:.1f}" for k, sc in v["val_scores"].items()) + ").", "",
                      "| policy | " + " | ".join(PRIMARY + SECONDARY) + " |", "| :-- |" + " --: |" * 5]
            for pol, ms in v["grid"]["policies"].items():
                lines.append(f"| {pol} | " + " | ".join(fmt(*ms[m], 1) if m in ms and not np.isnan(ms[m][0]) else "–"
                                                       for m in PRIMARY + SECONDARY) + " |")
            ow = v["other"]["policies"][SWARM]
            lines += ["", "Other weight's swarm (descriptive): " + ", ".join(f"{m} {fmt(*ow[m], 1)}" for m in PRIMARY), ""]
        lines += ["| test | difference | p | p (Holm) |", "| :-- | --: | --: | --: |"]
        lines += [f"| {t['test']} | {fmt(t['diff'], t['diff_lo'], t['diff_hi'])} | {fp(t['p_value'])} | "
                  f"{fp(t['p_holm'])} |" for t in f5] + [""]
    res["hypotheses"].setdefault("H8", {"status": "pending"})

    f6 = []
    for label, name in (("formal-wildfire-dqn", "DQN from scratch"), ("formal-wildfire-mappo", "MAPPO")):
        c = robustness_cells(label)
        if not c:
            continue
        for noise in ("normal", "sensor noise 0.1", "sensor noise 0.3"):
            sw, rl = c.get((SWARM, noise)), c.get(("nearest-fire rule (from observations)", noise))
            if sw is None or rl is None:
                continue
            t = {"test": f"{name} - rule from observations, {noise}", "method": name, "noise": noise,
                 "seeds": sw.shape[0], "swarm": ci(sw), "rule": ci(rl), **paired_test(sw, rl[0], resamples=R)}
            (f6 if noise != "normal" else res.setdefault("h9_normal", [])).append(t)
    if f6:
        for t, a_ in zip(f6, holm([t["p_value"] for t in f6])):
            t["p_holm"] = a_
        res["families"]["F6"] = f6
        better = [t for t in f6 if t["p_holm"] < 0.05 and t["diff"] > 0]
        rep = any(t["method"] == "MAPPO" and t["noise"] == "sensor noise 0.3" for t in better)
        status = "pass" if all(t["method"] == "MAPPO" and t["noise"] == "sensor noise 0.3" for t in better) else "fail"
        res["hypotheses"]["H9"] = {"status": status + ("; MAPPO exception replicates" if rep else
                                                       "; MAPPO exception does not replicate")}
        lines += [f"## H9 (fresh seeds 10-14, sensor-fair, family F6): {res['hypotheses']['H9']['status']}", "",
                  "| comparison | seeds | swarm | rule | difference | p | p (Holm) |",
                  "| :-- | --: | --: | --: | --: | --: | --: |"]
        for t in res.get("h9_normal", []) + f6:
            lines.append(f"| {t['test']} | {t['seeds']} | {fmt(*t['swarm'], 1)} | {fmt(*t['rule'], 1)} | "
                         f"{fmt(t['diff'], t['diff_lo'], t['diff_hi'], 1)} | {fp(t['p_value'])} | "
                         f"{fp(t['p_holm']) if 'p_holm' in t else '–'} |")
        lines.append("")
    res["hypotheses"].setdefault("H9", {"status": "pending"})

    hyb25 = hybrid_cells("formal-wildfire-hybrid25")
    if hyb25:
        sw, rl = hyb25.get(("swarm", "off", 1000, 0.0)), hyb25.get(("rule", "-", 1000, 0.0))
        if sw is not None and rl is not None:
            t = paired_test(sw, rl[0], resamples=R)
            res["hypotheses"]["H10"] = {"status": "pass" if t["diff_hi"] < 0 else "fail", "test": t,
                                        "fires": int(rl.shape[1])}
            lines += [f"## H10 (25 fires per size): {res['hypotheses']['H10']['status'].upper()}", "",
                      f"6-drone hybrid, gate off, minus nearest-fire rule at 1,000 drones: "
                      f"{fmt(t['diff'], t['diff_lo'], t['diff_hi'], 1)} points, p={fp(t['p_value'])} "
                      f"({sw.shape[0]} seeds x {rl.shape[1]} fires).", ""]
            sizes = sorted({k[2] for k in hyb25})
            lines += ["| policy | noise | " + " | ".join(f"{n:,}" for n in sizes) + " |",
                      "| :-- | --: |" + " --: |" * len(sizes)]
            for pol, gate in (("rule", "-"), ("obsrule", "-"), ("swarm", "on"), ("swarm", "off")):
                for noise in sorted({k[3] for k in hyb25}):
                    row = [hyb25.get((pol, gate, n, noise)) for n in sizes]
                    if all(x is None for x in row):
                        continue
                    nm = {"rule": "nearest-fire rule (true state)", "obsrule": "rule from observations",
                          "swarm": f"hybrid, gate {gate}"}[pol]
                    lines.append(f"| {nm} | {noise} | " + " | ".join(fmt(*ci(x), 1) if x is not None else "–"
                                                                    for x in row) + " |")
            lines.append("")
    res["hypotheses"].setdefault("H10", {"status": "pending"})

    lines = lines[:4] + ["| hypothesis | result |", "| :-- | :-- |"] + \
        [f"| {h} | {v['status']} |" for h, v in sorted(res["hypotheses"].items(), key=lambda kv: int(kv[0][1:]))] \
        + [""] + lines[4:]
    OUT.mkdir(parents=True, exist_ok=True)
    write_tex(res, {"hybrid": hyb, "large": large, "hybrid25": hyb25})
    (OUT / "hypotheses.md").write_text("\n".join(lines) + "\n")
    (OUT / "hypotheses.json").write_text(json.dumps(res, indent=1, default=lambda o: str(o)) + "\n")
    print("\n".join(lines))
    return res


# ----------------------------------------------------------------------------------------- LaTeX

STATEMENTS = {
    "H1": "ERCOT 2023--2024: swarm beats the best tuned baseline on both primary metrics",
    "H2": "Ontario 2024--2025: swarm beats the best tuned baseline on both primary metrics",
    "H3": "2020 with aligned (Open-Meteo) weather: spread cut within $\\pm$1 point of 10.8\\%",
    "H4": "Effect of the oracle flat level (estimate only)",
    "H5": "Under equal sensor noise, no learned swarm is better than the rule",
    "H6": "Large-forest gated hybrid beats the rule at 1{,}000 drones",
    "H7": "Each ablation lowers the 2020 swarm's spread cut (reported per ablation)",
    "H8": "Peak-aware swarm beats the best tuned rule on both primary metrics, both grids (addendum)",
    "H9": "Fresh seeds: no swarm without rule input beats the rule from observations under noise, "
          "except MAPPO at noise 0.3 (addendum)",
    "H10": "With 25 fires per size, the ungated 6-drone hybrid is below the rule at 1{,}000 drones (addendum)",
}
TEX_POL = {SWARM: "Swarm (VDN, trained)", "no battery": "No battery", "threshold rule": "Threshold rule",
           "proportional rule": "Proportional rule", "time-of-day rule": "Time-of-day rule",
           "MPC (24 h forecast)": "MPC, 24\\,h", "optimum: min peak (perfect foresight)": "Bound: min peak",
           "optimum: flattest (perfect foresight)": "Bound: flattest"}


def _t(m, lo, hi, d=1):
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def _tp(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def _table(name: str, caption: str, label: str, cols: str, head: str, rows: list[str], small=True) -> None:
    body = ["\\begin{table}[t]", "\\centering", "\\small" if small else "", f"\\caption{{{caption}}}",
            f"\\label{{{label}}}", "\\begin{adjustbox}{max width=\\linewidth}", f"\\begin{{tabular}}{{{cols}}}",
            "\\toprule", head + " \\\\", "\\midrule", *[r + " \\\\" for r in rows], "\\bottomrule",
            "\\end{tabular}", "\\end{adjustbox}", "\\end{table}", ""]
    (OUT / "tex").mkdir(parents=True, exist_ok=True)
    (OUT / "tex" / f"{name}.tex").write_text("\n".join(b for b in body if b != ""))


def write_static_tex() -> None:
    """Datasets, tuned settings, sensitivity and compute tables (inputs that are not hypothesis tests)."""
    open_dir = REPO / "apps" / "energy" / "data" / "open"
    rows = []
    for region, name, src in (("ercot_coast", "ERCOT COAST load + Houston weather", "ERCOT archives; Open-Meteo"),
                              ("ieso_ontario", "Ontario Demand + Toronto weather", "IESO reports; Open-Meteo")):
        f = open_dir / f"{region}.json"
        if f.exists():
            d = json.loads(f.read_text())
            rows.append(f"{name} & {d['first'][:4]}--{d['last'][:4]} & {d['rows']:,} & {d['missing_load_hours']} & "
                        f"{d['load_mw_mean']:,.0f} / {d['load_mw_max']:,.0f} & {src}".replace(",", "{,}")
                        .replace("{,} Open", ", Open").replace("archives{,}", "archives,").replace("reports{,}", "reports,"))
    rows.append("ERCOT COAST + NSRDB (first paper) & 2020 & 8{,}784 & 0 & -- & ERCOT; NREL NSRDB (UTC-stamped)")
    _table("formal-datasets", "Grid datasets. Load is hourly, start-of-hour, local clock of the operator; weather is "
           "ERA5-based reanalysis from Open-Meteo (CC BY 4.0). Missing hours are before interpolation; the spring daylight-saving hour does not exist on the operator's clock and is not counted.",
           "tab:datasets", "p{4.3cm}lrrrp{3.2cm}", "Dataset & Years & Hours & Missing & Mean / max MW & Sources", rows)
    rows = []
    for label, name in (("formal-ercot", "ERCOT"), ("formal-ontario", "Ontario"), ("formal-2020", "ERCOT 2020")):
        f = OUT / f"tuning-{label}.json"
        if not f.exists():
            continue
        t = json.loads(f.read_text())
        for rule, v in t["rules"].items():
            prm = ", ".join(f"{k}={val}" for k, val in v["best"]["params"].items())
            best = " (best)" if rule == t["best_baseline"] else ""
            rows.append(f"{name} & {TEX_POL.get(rule, rule)}{best} & {prm} & {v['best']['spread_cut_pct']:.1f} & "
                        f"{v['best']['daily_peak_cut_mw']:.0f}")
    if rows:
        _table("formal-tuning", "Rule settings chosen on the validation split only (grids fixed in the "
               "pre-registration) and their validation scores: spread cut (\\%) and mean daily peak cut (MW).",
               "tab:tuning", "llp{3.6cm}rr", "Grid & Rule & Chosen setting & Spread & Daily peak", rows)
    rows = []
    for region in ("ercot", "ontario"):
        f = REPO / "results" / f"robustness-formal-{region}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        for sc in d["scenarios"]:
            for pol in (SWARM, "time-of-day rule", "proportional rule", "MPC (24 h forecast)"):
                rows_ = sc["policies"].get(pol)
                if not rows_:
                    continue
                sp = np.array([[e["std_reduction_pct"] for e in seed] for seed in rows_], float)
                pk = np.array([[e["daily_peak_cut_mw"] for e in seed] for seed in rows_], float)
                rows.append(f"{region.upper() if region == 'ercot' else 'Ontario'} & {sc['name']} & "
                            f"{TEX_POL.get(pol, pol)} & {sp.mean():.1f} & {pk.mean():.0f}")
    if rows:
        _table("formal-sensitivity", "Sensitivity of the trained grid swarms to fleet size and battery duration, "
               "without retraining; rules keep their tuned settings. Means over seeds and test months.",
               "tab:sensitivity", "llp{3.2cm}rr", "Grid & Fleet & Policy & Spread cut & Daily peak cut", rows)
    f = OUT / "compute.json"
    if f.exists():
        d = json.loads(f.read_text())
        rows = [f"{k.replace('_', '-')} & {v['jobs']} & {v['job_minutes']:.0f} & "
                f"{(v['train_minutes_per_seed'] or 0):.1f}" for k, v in sorted(d["by_label"].items())
                if k not in ("plan", "collect")]
        rows.append(f"\\midrule Total & & {d['total_job_minutes']:,.0f} & ".replace(",", "{,}"))
        _table("formal-compute", "Compute of the formal study on GitHub-hosted runners (4 vCPU, no GPU): jobs, "
               "job-minutes including installation, and training minutes per seed.", "tab:compute-formal",
               "lrrr", "Experiment & Jobs & Job-minutes & Train min/seed", rows)


def write_tex(res: dict, cells: dict) -> None:
    write_static_tex()
    H = res["hypotheses"]
    rows = []
    for h in sorted(STATEMENTS, key=lambda k: int(k[1:])):
        st = H.get(h, {}).get("status", "pending")
        rows.append(f"{h} & {STATEMENTS[h]} & {st}")
    _table("formal-hypotheses", "Pre-registered hypotheses and outcomes. Pass/fail follows the rule fixed in advance "
           "(Holm-adjusted $p<0.05$ within each family where a claim of superiority is made).", "tab:hypotheses",
           "lp{10.4cm}l", "& Hypothesis & Result", rows)
    for h, name in (("H1", "ercot"), ("H2", "ontario")):
        g = H.get(h, {}).get("grid")
        if not g:
            continue
        rows = []
        for p, ms in g["policies"].items():
            if p == "no battery":
                continue
            nm = TEX_POL.get(p, p) + (" (best on validation)" if p == g["best_baseline"] else "")
            rows.append(nm + " & " + " & ".join(_t(*ms[m]) if m in ms else "--" for m in
                                                ("std_reduction_pct", "daily_peak_cut_mw", "peak_reduction_mw", "top50_cut_mw",
                                                 "cycles")))
        tests = res["families"]["F1" if h == "H1" else "F2"]
        diff = "; ".join(f"{'spread' if 'std' in t['test'] else 'daily peak'} "
                         f"{t['diff']:+.2f} [{t['diff_lo']:+.2f}, {t['diff_hi']:+.2f}], Holm $p$={_tp(t['p_holm'])}"
                         for t in tests)
        region = "ERCOT COAST, test 2023--2024" if h == "H1" else "Ontario, test 2024--2025"
        _table(f"formal-{name}", f"{region}: {g['seeds']} training seeds, {g['episodes']} monthly test episodes. "
               "Spread cut (\\%), mean daily peak cut (MW), cut of each month's highest hour (MW), cut over each "
               "month's 50 highest-load hours (MW), and full battery cycles per month. Mean [95\\% CI]. Bounds use perfect foresight. Swarm minus best baseline: "
               f"{diff}.", f"tab:formal-{name}", "lrrrrr",
               "Policy & Spread cut & Daily peak cut & Monthly peak cut & Top-50 h cut & Cycles", rows)
    f4 = res["families"].get("F4")
    if f4:
        rows = [f"{t['test'].replace('[', '{[}').replace(']', '{]}')} & {t['diff']:+.2f} [{t['diff_lo']:+.2f}, "
                f"{t['diff_hi']:+.2f}] & {_tp(t['p_value'])} & {_tp(t['p_holm'])}" for t in f4]
        full = H["H7"]["full_model"]
        _table("formal-ablations", f"Ablations of the 2020 grid swarm (forecast flat level, 5 seeds each): change in "
               f"spread cut against the full model ({_t(*full, 2)}\\%). Holm within the family.", "tab:ablations",
               "lrrr", "Ablation & Difference (points) & $p$ & $p$ (Holm)", rows)
    f3 = res["families"].get("F3")
    if f3:
        rows = [f"{t['test'].replace('H5 ', '').replace('H6 ', '')} & {t['diff']:+.1f} [{t['diff_lo']:+.1f}, "
                f"{t['diff_hi']:+.1f}] & {_tp(t['p_value'])} & {_tp(t['p_holm'])}" for t in f3]
        _table("formal-wildfire", "Wildfire family F3: forest saved, learned swarm minus rule (points), paired on the "
               "same fires. H5 tests use the rule computed from the drones' own noisy inputs.", "tab:formal-wildfire",
               "p{8.2cm}rrr", "Comparison & Difference & $p$ & $p$ (Holm)", rows)
    sf = res.get("exploratory_sensor_fair")
    if sf:
        rows = [f"{t['test']} & {t['seeds']} & {_t(*t['swarm'])} & {_t(*t['rule'])} & "
                f"{t['diff']:+.1f} [{t['diff_lo']:+.1f}, {t['diff_hi']:+.1f}] & {_tp(t['p_value'])}" for t in sf]
        _table("formal-sensor-fair", "Exploratory, not pre-registered: learned swarms without rule input against the "
               "nearest-fire rule computed from the same noisy observations (6 drones, 50 test fires, same noise draws). "
               "Forest saved (\\%), mean [95\\% CI]; difference in points. Unadjusted $p$.", "tab:sensor-fair",
               "p{6.2cm}rrrrr", "Comparison & Seeds & Swarm & Rule & Difference & $p$", rows)
    for key, title in (("hybrid", "6-drone-trained hybrid"), ("large", "large-forest-trained hybrid"),
                       ("hybrid25", "6-drone-trained hybrid, retrained for H10")):
        c = cells.get(key)
        if not c:
            continue
        sizes = sorted({k[2] for k in c})
        rows = []
        for pol, gate, label in (("rule", "-", "Nearest-fire rule (true state)"),
                                 ("obsrule", "-", "Rule from observations"),
                                 ("swarm", "on", "Hybrid, gate on"), ("swarm", "off", "Hybrid, gate off")):
            for noise in sorted({k[3] for k in c}):
                r = [c.get((pol, gate, n, noise)) for n in sizes]
                if all(v is None for v in r):
                    continue
                rows.append(f"{label} & {noise:g} & " + " & ".join(f"{np.mean(v):.1f}" if v is not None else "--"
                                                                  for v in r))
        _table(f"formal-scale-{key}", f"Forest saved (\\%) by swarm size and sensor noise $\\sigma$, {title} "
               f"(5 seeds, {max(v.shape[1] for v in c.values())} unseen fires per size; means).", f"tab:formal-scale-{key}", "llrrrr" if len(sizes) == 4
               else "ll" + "r" * len(sizes), "Policy & $\\sigma$ & " + " & ".join(f"{n:,}".replace(",", "{,}")
                                                                            for n in sizes), rows)

    h8 = res.get("h8_grids")
    if h8:
        rows = []
        for gn, v in h8.items():
            g, o = v["grid"], v["other"]
            region = "ERCOT" if gn == "ercot" else "Ontario"
            ow = 50 if v["weight"] == 10 else 10
            for nm, ms in ((f"Peak-aware swarm, $w={v['weight']}$ (chosen)", g["policies"][SWARM]),
                           (f"Peak-aware swarm, $w={ow}$", o["policies"][SWARM]),
                           ("Time-of-day rule (best rule)", g["policies"]["time-of-day rule"])):
                rows.append(f"{region} & {nm} & " + " & ".join(_t(*ms[m]) for m in
                                                               ("std_reduction_pct", "daily_peak_cut_mw",
                                                                "peak_reduction_mw", "top50_cut_mw")))
        tests = "; ".join(f"{'ERCOT' if t['grid'] == 'ercot' else 'Ontario'} "
                          f"{'spread' if 'std' in t['test'] else 'daily peak'} {t['diff']:+.2f} "
                          f"[{t['diff_lo']:+.2f}, {t['diff_hi']:+.2f}], Holm $p$={_tp(t['p_holm'])}"
                          for t in res["families"]["F5"])
        _table("formal-peak", "H8: peak-aware swarms (team reward plus $w\\times$ daily peak cut, checkpoints and "
               "$w$ chosen on the validation score used to tune the rules), 5 seeds, 24 monthly test episodes. "
               f"Mean [95\\% CI]. Chosen swarm minus rule: {tests}.", "tab:formal-peak", "llrrrr",
               "Grid & Policy & Spread cut & Daily peak cut & Monthly peak cut & Top-50 h cut", rows)
    f6 = res["families"].get("F6")
    if f6:
        rows = [f"{t['test']} & {t['seeds']} & {_t(*t['swarm'])} & {_t(*t['rule'])} & "
                f"{t['diff']:+.1f} [{t['diff_lo']:+.1f}, {t['diff_hi']:+.1f}] & {_tp(t['p_value'])} & "
                + (_tp(t["p_holm"]) if "p_holm" in t else "--") for t in res.get("h9_normal", []) + f6]
        _table("formal-h9", "H9: learned swarms without rule input, fresh training seeds 10--14, against the rule "
               "computed from the same noisy observations (6 drones, 50 test fires). Forest saved (\\%). Holm within "
               "family F6 (noise rows only).", "tab:formal-h9", "p{5.6cm}rrrrrr",
               "Comparison & Seeds & Swarm & Rule & Difference & $p$ & $p$ (Holm)", rows)


if __name__ == "__main__":
    main()
