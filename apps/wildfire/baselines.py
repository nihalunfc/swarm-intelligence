"""Simple rules the drone swarm must beat."""

import numpy as np

from .env import BURNING, DOWN, DROP, HOLD, LEFT, RIGHT, UP


def no_drones(env, obs, mask):
    return np.full(env.n_agents, HOLD)


def random_valid(env, obs, mask):
    noise = env.rng.random(mask.shape) * mask
    return noise.argmax(-1)


def _toward(y, x, ty, tx):
    if ty > y:
        return DOWN
    if ty < y:
        return UP
    if tx > x:
        return RIGHT
    if tx < x:
        return LEFT
    return HOLD


def nearest_fire(env, obs, mask):
    """The dashboard's original rule: fly to the nearest fire and drop; return to base when empty."""
    fy, fx = np.nonzero(env.grid == BURNING)
    actions = np.full(env.n_agents, HOLD)
    pad = env._pad_distance()
    for i, (y, x) in enumerate(env.pos):
        if env.payload[i] == 0:
            actions[i] = HOLD if pad[0][i] == 0 else _toward(y, x, *pad[1][i])
        elif env.grid[y, x] == BURNING and mask[i, DROP]:
            actions[i] = DROP
        elif len(fy):
            # Small random tie-break so the swarm spreads out across the fire front.
            d = np.abs(fy - y) + np.abs(fx - x) + env.rng.random(len(fy)) * 2
            j = d.argmin()
            actions[i] = _toward(y, x, fy[j], fx[j])
    return actions


def _step_toward(dy, dx, thr):
    if abs(dy) > thr:
        return DOWN if dy > 0 else UP
    if abs(dx) > thr:
        return RIGHT if dx > 0 else LEFT
    return HOLD


def nearest_fire_from_obs(env, obs, mask):
    """The nearest-fire rule computed only from each drone's own observation vector.

    It reads the same inputs a learned drone gets (fire under the drone, payload, direction to the
    nearest fire, direction to the nearest pad), so observation noise in robustness tests reaches it
    exactly as it reaches the swarm (formal study, H5). Without noise it should match
    ``nearest_fire`` closely. Its random tie-break covers the fires in the drone's view window, since
    beyond it the observation names only the nearest fire.
    """
    w = 2 * env.r + 1
    R = float(env.G) if env.obs_mode == "global" else env.obs_range
    o = np.asarray(obs, dtype=float)
    base = 3 * w * w
    fire_here = o[:, env.r * w + env.r]
    payload = o[:, base + 2] * env.max_payload
    near = o[:, base + 3:base + 6]
    pad = o[:, base + 6:base + 8]
    thr = 0.5 / R
    actions = np.full(env.n_agents, HOLD)
    for i in range(env.n_agents):
        if payload[i] < 0.5:
            actions[i] = _step_toward(pad[i, 0], pad[i, 1], thr)
        elif fire_here[i] > 0.5 and mask[i, DROP]:
            actions[i] = DROP
        elif near[i, 2] > 0.25 / R:
            # Same small random tie-break as the rule, among the fires the drone can see in its window.
            win = o[i, :w * w].reshape(w, w) > 0.5
            ys, xs = np.nonzero(win)
            if len(ys):
                d = np.abs(ys - env.r) + np.abs(xs - env.r) + env.rng.random(len(ys)) * 2
                j = d.argmin()
                actions[i] = _step_toward(ys[j] - env.r, xs[j] - env.r, 0.5)
            else:
                actions[i] = _step_toward(near[i, 0], near[i, 1], thr)
        if not mask[i, actions[i]]:
            actions[i] = HOLD
    return actions


BASELINES = {"no drones": no_drones, "random": random_valid, "nearest-fire rule": nearest_fire,
             "nearest-fire rule (from observations)": nearest_fire_from_obs}
