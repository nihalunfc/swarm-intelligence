"""Mean absolute percentage error of the day-ahead flat-level forecast and the hourly MPC forecast
on each grid's test period. Writes results/formal/forecast.md and .json.

Usage: python experiments/formal/forecast_error.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from apps.energy import data as D  # noqa: E402

CASES = [  # name, data path, fit end (validation start), test start, test end
    ("ERCOT 2020 (Oct-Dec)", None, "2020-09-01", "2020-10-01", "2021-01-01"),
    ("ERCOT COAST 2023-2024", "apps/energy/data/open/ercot_coast.csv", "2022-01-01", "2023-01-01", "2025-01-01"),
    ("Ontario 2024-2025", "apps/energy/data/open/ieso_ontario.csv", "2023-01-01", "2024-01-01", "2026-01-01"),
]


def mape(y, f) -> float:
    y, f = np.asarray(y, float), np.asarray(f, float)
    ok = ~np.isnan(f)
    return float(np.mean(np.abs(f[ok] - y[ok]) / y[ok]) * 100)


def main() -> None:
    out = []
    for name, path, fit_end, t0, t1 in CASES:
        df = D.load(path)
        df = df[df.timestamp < pd.Timestamp(t1)].reset_index(drop=True)
        day = D.forecast_day_mean(df, fit_end)
        hour = D.forecast_hourly(df, fit_end)
        true_day = D.day_mean_target(df)
        test = (df.timestamp >= pd.Timestamp(t0)).to_numpy()
        out.append({"case": name, "day_mean_mape_pct": mape(true_day[test], day[test]),
                    "hourly_mape_pct": mape(df.load_mw.to_numpy()[test], hour[test])})
    lines = ["# Forecast error on the test periods", "",
             "Mean absolute percentage error. Day mean: the flat-level forecast (`data.forecast_day_mean`). "
             "Hourly: the MPC forecast (`data.forecast_hourly`). Both fitted on data before the validation start.", "",
             "| test period | day-mean MAPE (%) | hourly MAPE (%) |", "| :-- | --: | --: |"]
    lines += [f"| {r['case']} | {r['day_mean_mape_pct']:.1f} | {r['hourly_mape_pct']:.1f} |" for r in out]
    dest = REPO / "results" / "formal"
    (dest / "forecast.md").write_text("\n".join(lines) + "\n")
    (dest / "forecast.json").write_text(json.dumps(out, indent=2) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
