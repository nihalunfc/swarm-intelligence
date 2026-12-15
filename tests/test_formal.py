"""Formal study (docs/formal-study/PREREGISTRATION.md): forecast flat level, tuned rules, monthly test
episodes, ablation switches, the rule from observations and the hybrid scale post step."""

import json
import os
import subprocess
import sys

import numpy as np
import pytest
import yaml

import apps.energy as energy
import apps.wildfire as wildfire
from swarm.trainer import evaluate_episodes

QUICK = ["train.total_steps=300", "train.num_envs=2", "train.learning_starts=100", "train.batch_size=32",
         "train.log_every=100000", "train.eval_every=150"]
BASE = "configs/formal/energy-2020-forecast.yaml"


def _env_cfg(**kw):
    return {**yaml.safe_load(open(BASE))["env"], **kw}


def test_forecast_level_uses_no_future_and_months_split_the_test():
    from apps.energy.env import _prepared

    train, val, test, _ = _prepared(None, "2020-10-01", "2020-09-01", "forecast")
    # The forecast flat level is constant within a day and is not the true daily mean.
    day = test.groupby(test.timestamp.dt.date)
    assert (day.target_mw.nunique() == 1).all()
    assert not np.allclose(day.target_mw.first().to_numpy(), day.load_mw.mean().to_numpy())
    env = energy.make_env(_env_cfg(), "test", 10_000)
    starts = []
    for k in range(3):
        env.reset(seed=10_000 + k)
        starts.append(env.timestamps[env.start])
    assert [str(s)[:7] for s in starts] == ["2020-10", "2020-11", "2020-12"]


def test_default_rules_reproduce_the_first_paper():
    cfg = yaml.safe_load(open("configs/energy.yaml"))["env"]
    row = evaluate_episodes(energy, cfg, energy.BASELINES["proportional rule"], 1, 10_000, "test")[0]
    assert abs(row["std_reduction_pct"] - 9.06) < 0.01


def test_tuned_rule_params_change_behaviour_and_all_rules_run():
    for pol in energy.BASELINES.values():
        rows = evaluate_episodes(energy, _env_cfg(), pol, 1, 10_000, "test")
        assert {"daily_peak_cut_mw", "top50_cut_mw", "cycles"} <= set(rows[0])
    a = evaluate_episodes(energy, _env_cfg(rule_params={"time_of_day": {"start": 14, "length": 4}}),
                          energy.BASELINES["time-of-day rule"], 1, 10_000, "test")[0]
    b = evaluate_episodes(energy, _env_cfg(rule_params={"time_of_day": {"start": 19, "length": 3}}),
                          energy.BASELINES["time-of-day rule"], 1, 10_000, "test")[0]
    assert a["std_reduction_pct"] != b["std_reduction_pct"]


def test_ablation_switches():
    full = energy.make_env(_env_cfg(), "train", 0)
    for drop, less in (["weather"], 3), (["calendar"], 4), (["swarm_soc"], 1):
        env = energy.make_env(_env_cfg(drop_features=drop), "train", 0)
        assert env.obs_dim == full.obs_dim - less and env.reset().shape == (env.n_agents, env.obs_dim)
    env = energy.make_env(_env_cfg(reward_mode="individual"), "train", 0)
    env.reset(seed=0)
    _, r, _, _, info = env.step(np.full(env.n_agents, 2))
    assert r == 0.0 and info["agent_rewards"].shape == (env.n_agents,)


@pytest.mark.parametrize("extra", [[], ["agent.mixer=independent"], ["agent.agent_id=true"],
                                   ["env.drop_features=[weather]"], ["agent.hidden=[256,256]"],
                                   ["env.reward_mode=individual", "agent.mixer=independent"]])
def test_formal_energy_trains_end_to_end(tmp_path, extra):
    pytest.importorskip("torch")
    from swarm.cli import main

    main(["train", "--config", BASE, "--out", str(tmp_path), "--set", *QUICK, *extra])
    rows = json.loads(next(tmp_path.glob("*/*/results.json")).read_text())
    assert {r["policy"] for r in rows} >= {"swarm (trained)", "time-of-day rule", "MPC (24 h forecast)"}


def test_rule_from_observations_matches_the_rule_without_noise():
    cfg = yaml.safe_load(open("configs/wildfire.yaml"))["env"]
    res = {n: np.array([r["forest_saved_pct"] for r in evaluate_episodes(wildfire, cfg, wildfire.BASELINES[n], 200,
                                                                         20_000, "val")])
           for n in ("nearest-fire rule", "nearest-fire rule (from observations)")}
    d = res["nearest-fire rule (from observations)"] - res["nearest-fire rule"]
    assert abs(d.mean()) < 3.0


def test_hybrid_scale_post_step_runs(tmp_path):
    pytest.importorskip("torch")
    from swarm.cli import main

    main(["train", "--config", "configs/formal/wildfire-large.yaml", "--out", str(tmp_path), "--set", *QUICK,
          "pretrain.demo_steps=200", "pretrain.updates=20", "eval.episodes=1", "eval.val_episodes=1"])
    run = next(tmp_path.glob("wildfire/*"))
    out = subprocess.run([sys.executable, "experiments/wildfire_hybrid_scale.py", "--family", f"h={run}",
                          "--val-sizes", "100", "--sizes", "24", "100", "--noise", "0", "0.1", "--obs-rule",
                          "--episodes", "1", "--workers", "1", "--out", str(run / "hybrid-scale")],
                         capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "core:."})
    assert out.returncode == 0, out.stderr[-2000:]
    data = json.loads((run / "hybrid-scale.json").read_text())
    assert any(e["policy"] == "obsrule" for e in data["episodes"])


def test_peak_reward_sums_to_daily_peak_cut():
    """H8: the peak term of each day sums to w x (max(peak load, level) - max(peak net, level)) / fleet."""
    from apps.energy.env import make_env

    cfg = yaml.safe_load(open("configs/formal/ercot.yaml"))["env"]
    base, peak = (make_env({**cfg, "peak_weight": w}, "val", 0) for w in (0.0, 10.0))
    rng = np.random.default_rng(0)
    for env in (base, peak):
        env.reset(seed=0)
    diffs = []
    for _ in range(72):
        a = rng.integers(0, 3, base.n_agents)
        r0, r1 = base.step(a)[1], peak.step(a)[1]
        diffs.append(float(np.sum(r1) - np.sum(r0)))
    lo, ne, tg = np.asarray(peak._orig), np.asarray(peak._net), peak.target[peak.start:peak.start + 72]
    for d in range(3):
        s = slice(24 * d, 24 * d + 24)
        want = 10.0 * (max(lo[s].max(), tg[s][0]) - max(ne[s].max(), tg[s][0])) / peak.fleet_mw
        assert abs(sum(diffs[s]) - want) < 1e-6
