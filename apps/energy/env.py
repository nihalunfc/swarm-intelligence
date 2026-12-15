"""Battery swarm on the ERCOT COAST grid.

Each agent is one battery. It sees the grid signal (load, weather, time of day,
how far load is from today's flat level), its own state of charge and the
swarm's average state of charge, and chooses charge, idle or discharge. The
team reward is how much closer the net load gets to the day's flat level,
so peaks are shaved and troughs are filled.
"""

import numpy as np
import pandas as pd

from swarm.env import SwarmEnv

from . import data as D

CHARGE, IDLE, DISCHARGE = 0, 1, 2

_CACHE: dict = {}


def _prepared(path, test_start, val_start=None, target_mode="oracle", test_end=None, data_start=None):
    """Chronological train / validation / test frames and the training-set scaling.

    With ``val_start`` the months between it and ``test_start`` are a validation
    period used to choose settings and checkpoints; test is only for the final report.
    ``target_mode`` sets each hour's flat level: ``oracle`` is that day's true mean load
    (future information, as in the first paper); ``forecast`` is a day-ahead forecast of it
    fitted on the training split (``data.forecast_day_mean``). ``load_fc`` is the hourly
    load forecast that MPC may use (``data.forecast_hourly``).
    """
    key = (str(path), test_start, val_start, target_mode, test_end, data_start)
    if key not in _CACHE:
        df = D.load(path)
        if data_start:
            df = df[df.timestamp >= pd.Timestamp(data_start)].reset_index(drop=True)
        if test_end:
            df = df[df.timestamp < pd.Timestamp(test_end)].reset_index(drop=True)
        fit_end = val_start or test_start
        if target_mode == "oracle":
            df["target_mw"] = D.day_mean_target(df)
        elif target_mode == "forecast":
            df["target_mw"] = D.forecast_day_mean(df, fit_end)
        else:
            raise ValueError(f"target_mode must be 'oracle' or 'forecast', not {target_mode!r}")
        df["load_fc"] = D.forecast_hourly(df, fit_end)
        train, test = D.split(df, test_start)
        val = None
        if val_start:
            train, val = D.split(train, val_start)
        cols = ["load_mw", "ghi", "temp_c", "wind_ms"]
        stats = {c: (train[c].mean(), train[c].std() + 1e-6) for c in cols}
        _CACHE[key] = (train, val, test, stats)
    return _CACHE[key]


FEATURE_GROUPS = ("load", "weather", "calendar", "swarm_soc")


class EnergySwarmEnv(SwarmEnv):
    n_actions = 3
    null_action = IDLE  # a failed battery sits idle (robustness tests)

    def __init__(self, frame, stats, n_agents=10, capacity_mwh=400.0, max_rate_mw=100.0,
                 round_trip_efficiency=0.90, initial_soc=0.5, episode_hours=168, seed=0,
                 drop_features=(), reward_mode="team", segments=None, rule_params=None, peak_weight=0.0):
        self.n_agents = int(n_agents)
        self.capacity = float(capacity_mwh)
        self.rate = float(max_rate_mw)
        self.eta = float(np.sqrt(round_trip_efficiency))  # one-way efficiency
        self.initial_soc = float(initial_soc)
        self.episode_hours = int(episode_hours) if episode_hours else None
        self.rng = np.random.default_rng(seed)
        self.base_seed = int(seed)
        # Formal study options (defaults reproduce the first paper):
        #  drop_features: input groups removed for ablations (weather, calendar, swarm_soc);
        #  reward_mode: "team" (shared reward) or "individual" (each battery's difference reward:
        #    team reward minus the team reward had that battery stayed idle; the team reward is then 0);
        #  segments: "month" makes evaluation episode k the k-th calendar month of the split;
        #  rule_params: validation-tuned settings for the rules in baselines.py;
        #  peak_weight: adds w x (daily peak cut / fleet MW) to the team reward, paid hour by hour as the
        #    rise of each day's running maximum (started at the flat level) of load minus that of net load,
        #    so a day's peak rewards sum exactly to w x (max(peak load, level) - max(peak net, level)) / fleet.
        bad = set(drop_features) - set(FEATURE_GROUPS[1:])
        if bad:
            raise ValueError(f"drop_features: unknown groups {sorted(bad)}; use {FEATURE_GROUPS[1:]}")
        if reward_mode not in ("team", "individual"):
            raise ValueError("reward_mode must be 'team' or 'individual'")
        self.drop, self.reward_mode, self.rule_params = set(drop_features), reward_mode, dict(rule_params or {})
        self.peak_weight = float(peak_weight)
        if self.peak_weight and reward_mode != "team":
            raise ValueError("peak_weight needs reward_mode 'team'")

        # Arrays instead of DataFrame lookups: one row read per step is a slice, not iloc.
        self.load = frame["load_mw"].to_numpy(np.float64)
        self.target = frame["target_mw"].to_numpy(np.float64)
        self.load_fc = frame["load_fc"].to_numpy(np.float64) if "load_fc" in frame else self.load.copy()
        self.hour = frame["timestamp"].dt.hour.to_numpy()
        months = frame["timestamp"].dt.to_period("M").to_numpy()
        cuts = np.r_[0, np.nonzero(months[1:] != months[:-1])[0] + 1, len(months)]
        self.segments = list(zip(cuts[:-1], cuts[1:])) if segments == "month" else None
        self.timestamps = frame["timestamp"].to_numpy()
        hour = frame["timestamp"].dt.hour.to_numpy()
        dow = frame["timestamp"].dt.dayofweek.to_numpy()
        z = lambda c: (frame[c].to_numpy() - stats[c][0]) / stats[c][1]
        self.fleet_mw = self.n_agents * self.rate
        groups = {
            "load": [z("load_mw"), (self.load - self.target) / self.fleet_mw / 5.0],
            "weather": [z("ghi"), z("temp_c"), z("wind_ms")],
            "calendar": [np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24),
                         np.sin(2 * np.pi * dow / 7), np.cos(2 * np.pi * dow / 7)],
        }
        self.grid_features = np.stack([f for g, fs in groups.items() if g not in self.drop for f in fs],
                                      axis=1).astype(np.float32)
        self.obs_dim = self.grid_features.shape[1] + (1 if "swarm_soc" in self.drop else 2)
        self.t = self.start = self.end = 0
        self.energy = np.zeros(self.n_agents)

    # --- SwarmEnv API -------------------------------------------------
    def reset(self, seed=None):
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        n = len(self.load)
        if self.segments is not None:
            k = (int(seed if seed is not None else self.base_seed) - self.base_seed) % len(self.segments)
            self.start, self.end = (int(v) for v in self.segments[k])
        elif self.episode_hours and self.episode_hours < n:
            self.start = int(self.rng.integers(0, n - self.episode_hours))
            self.end = self.start + self.episode_hours
        else:
            self.start, self.end = 0, n
        self.t = self.start
        self.energy = np.full(self.n_agents, self.initial_soc * self.capacity)
        self._orig, self._net, self._hours, self._throughput = [], [], [], 0.0
        self._max_load = self._max_net = None
        return self._obs()

    def action_mask(self):
        m = np.ones((self.n_agents, 3), dtype=bool)
        m[:, CHARGE] = self.energy < self.capacity - 1e-6
        m[:, DISCHARGE] = self.energy > 1e-6
        return m

    def step(self, actions):
        a = np.asarray(actions)
        charge = a == CHARGE
        discharge = a == DISCHARGE
        draw = np.where(charge, np.minimum(self.rate, (self.capacity - self.energy) / self.eta), 0.0)
        removed = np.where(discharge, np.minimum(self.rate, self.energy), 0.0)
        self.energy = np.clip(self.energy + draw * self.eta - removed, 0.0, self.capacity)
        net_battery_mw = draw.sum() - removed.sum() * self.eta

        load, target = self.load[self.t], self.target[self.t]
        net = load + net_battery_mw
        reward = ((load - target) ** 2 - (net - target) ** 2) / self.fleet_mw ** 2
        agent_rewards = None
        if self.peak_weight:
            if self._max_load is None or (self._hours and self.hour[self.t] < self._hours[-1]):
                self._max_load = self._max_net = target  # a new day: running maxima start at the level
            new_load, new_net = max(self._max_load, load), max(self._max_net, net)
            reward += self.peak_weight * ((new_load - self._max_load) - (new_net - self._max_net)) / self.fleet_mw
            self._max_load, self._max_net = new_load, new_net
        if self.reward_mode == "individual":
            # Difference reward: how much worse the team would do if battery i had stayed idle.
            own = draw - removed * self.eta
            without = net - own
            agent_rewards = (((without - target) ** 2 - (net - target) ** 2) / self.fleet_mw ** 2).astype(np.float32)
            reward = 0.0
        self._orig.append(load)
        self._net.append(net)
        self._hours.append(self.hour[self.t])
        self._throughput += float(removed.sum())

        self.t += 1
        terminated = self.t >= self.end and (self.end == len(self.load) or self.segments is not None)
        truncated = self.t >= self.end and not terminated
        info = {"original_load": load, "net_load": net, "net_battery_mw": net_battery_mw,
                "avg_soc": float(self.energy.mean() / self.capacity)}
        if agent_rewards is not None:
            info["agent_rewards"] = agent_rewards
        obs = self._obs(min(self.t, len(self.load) - 1))
        return obs, float(reward), terminated, truncated, info

    def episode_metrics(self):
        o, n = np.asarray(self._orig), np.asarray(self._net)
        if len(o) == 0:
            return {}
        return {
            "par_before": float(o.max() / o.mean()),
            "par_after": float(n.max() / n.mean()),
            "peak_reduction_mw": float(o.max() - n.max()),
            "std_reduction_pct": float(100 * (1 - n.std() / o.std())),
            "hours": len(o),
            **self._formal_metrics(o, n),
        }

    def _formal_metrics(self, o, n):
        """Formal-study metrics: mean daily peak cut, cut over the 50 highest-load hours of the
        episode, and full battery cycles (energy discharged / fleet energy)."""
        h = np.asarray(self._hours)
        day = np.cumsum(np.r_[0, (h[1:] < h[:-1]).astype(int)])
        peaks = [(o[day == d].max() - n[day == d].max()) for d in np.unique(day)]
        top = np.argsort(o)[-min(50, len(o)):]
        std_cut = 100.0 * (1.0 - n.std() / o.std()) if o.std() > 0 else 0.0
        return {"daily_peak_cut_mw": float(np.mean(peaks)), "top50_cut_mw": float((o[top] - n[top]).mean()),
                "cycles": float(self._throughput / (self.n_agents * self.capacity)),
                # the validation score used to tune the rules (experiments/formal/tune_baselines.py)
                "val_score": float(std_cut + 100.0 * np.mean(peaks) / self.fleet_mw)}

    # --- helpers ------------------------------------------------------
    def _obs(self, t=None):
        t = self.t if t is None else t
        soc = self.energy / self.capacity
        shared = np.broadcast_to(self.grid_features[t], (self.n_agents, self.grid_features.shape[1]))
        parts = [shared, soc[:, None]]
        if "swarm_soc" not in self.drop:
            parts.append(np.full((self.n_agents, 1), soc.mean()))
        return np.concatenate(parts, axis=1).astype(np.float32)


def make_env(env_cfg: dict, split: str, seed: int) -> EnergySwarmEnv:
    cfg = dict(env_cfg)
    train, val, test, stats = _prepared(cfg.pop("data_path", None), cfg.pop("test_start", None),
                                        cfg.pop("val_start", None), cfg.pop("target_mode", "oracle"),
                                        cfg.pop("test_end", None), cfg.pop("data_start", None))
    segments = cfg.pop("eval_segments", None)
    if split != "train":
        cfg["segments"] = segments
    if split == "val" and val is None:
        raise ValueError("energy: set env.val_start to evaluate on a validation period")
    frame = {"train": train, "val": val}.get(split, test)
    if split != "train":
        cfg["episode_hours"] = cfg.get("eval_episode_hours")  # None = the whole held-out period
    cfg.pop("eval_episode_hours", None)
    return EnergySwarmEnv(frame, stats, seed=seed, **cfg)
