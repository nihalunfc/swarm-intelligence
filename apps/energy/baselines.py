"""Simple rules the battery swarm must beat.

Each rule reads its settings from ``env.rule_params[<rule key>]`` when given (the formal study tunes
them on the validation year, ``experiments/formal/tune_baselines.py``); without them the defaults
reproduce the first paper.
"""

import numpy as np

from .env import CHARGE, DISCHARGE, IDLE
from .references import mpc_policy


def _p(env, rule: str, key: str, default):
    return env.rule_params.get(rule, {}).get(key, default) if getattr(env, "rule_params", None) else default


def no_battery(env, obs, mask):
    return np.full(env.n_agents, IDLE)


def threshold(env, obs, mask):
    """Every battery discharges when load is above today's level and charges when below."""
    gap = env.load[env.t] - env.target[env.t]
    band = _p(env, "threshold", "band", 0.5) * env.rate
    act = DISCHARGE if gap > band else CHARGE if gap < -band else IDLE
    return np.where(mask[:, act], act, IDLE)


def _dispatch(env, mask, act, k):
    actions = np.full(env.n_agents, IDLE)
    if k <= 0:
        return actions
    order = np.argsort(-env.energy if act == DISCHARGE else env.energy)
    chosen = [i for i in order if mask[i, act]][:k]
    actions[chosen] = act
    return actions


def proportional(env, obs, mask):
    """Dispatch just enough batteries to close the gap, fullest (or emptiest) first."""
    gap = env.load[env.t] - env.target[env.t]
    k = int(min(env.n_agents, round(_p(env, "proportional", "gain", 1.0) * abs(gap) / env.rate)))
    return _dispatch(env, mask, DISCHARGE if gap > 0 else CHARGE, k)


def time_of_day(env, obs, mask):
    """Charge overnight (00:00-06:00), discharge evenly in a fixed afternoon/evening window.

    Window start and length are settings (``start``, ``length``); the number of batteries used per
    hour spreads the fleet's energy evenly over each window.
    """
    h = env.hour[env.t]
    start, length = int(_p(env, "time_of_day", "start", 17)), int(_p(env, "time_of_day", "length", 4))
    hours_of_energy = env.capacity / env.rate
    if start <= h < start + length:
        return _dispatch(env, mask, DISCHARGE, int(np.ceil(env.n_agents * min(1.0, hours_of_energy / length))))
    if h < 6:
        return _dispatch(env, mask, CHARGE, int(np.ceil(env.n_agents * min(1.0, hours_of_energy / env.eta / 6))))
    return np.full(env.n_agents, IDLE)


BASELINES = {"no battery": no_battery, "threshold rule": threshold, "proportional rule": proportional,
             "time-of-day rule": time_of_day, "MPC (24 h forecast)": mpc_policy()}

# Settings the formal study searches on the validation split (PREREGISTRATION.md, section 3).
TUNING_GRID = {
    "threshold rule": ("threshold", [{"band": b} for b in (0.25, 0.5, 1.0, 2.0)]),
    "proportional rule": ("proportional", [{"gain": g} for g in (0.5, 0.75, 1.0, 1.5)]),
    "time-of-day rule": ("time_of_day", [{"start": s, "length": n} for s in range(14, 20) for n in (3, 4, 5)]),
    "MPC (24 h forecast)": ("mpc", [{"forecast": f} for f in ("naive", "ridge")]),
}
