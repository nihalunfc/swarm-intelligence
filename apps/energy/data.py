"""Load the merged ERCOT + NREL dataset in either of its historical schemas.

Two column layouts exist in this project's history:

* the pipeline output (``Timestamp, NREL_GHI_W_m2, ..., ERCOT_COAST_Load_MW``)
* the 2020 cleaned sample (``timestamp, GHI, DNI, DHI, Temperature, Wind Speed, demand_mw``)

Both are mapped to one standard set of names here.
"""

from pathlib import Path

import numpy as np
import pandas as pd

COLUMN_MAP = {
    "timestamp": ["Timestamp", "timestamp"],
    "load_mw": ["load_mw", "ERCOT_COAST_Load_MW", "demand_mw", "COAST"],
    "ghi": ["ghi", "NREL_GHI_W_m2", "GHI"],
    "dni": ["dni", "NREL_DNI_W_m2", "DNI"],
    "dhi": ["dhi", "NREL_DHI_W_m2", "DHI"],
    "temp_c": ["temp_c", "NREL_Temperature_C", "Temperature"],
    "wind_ms": ["wind_ms", "NREL_Wind_Speed_m_s", "Wind Speed"],
}
REQUIRED = ["timestamp", "load_mw", "ghi", "temp_c", "wind_ms"]

REPO = Path(__file__).resolve().parents[2]
SAMPLE = Path(__file__).resolve().parent / "data" / "sample" / "ercot_nrel_2020.csv"


def resolve_path(path: str | None) -> Path:
    if not path:
        return SAMPLE
    p = Path(path)
    return p if p.is_absolute() else REPO / p


def load(path: str | None = None) -> pd.DataFrame:
    """Read a merged CSV and return standard columns sorted by time, one row per hour."""
    src = resolve_path(path)
    raw = pd.read_csv(src)
    out = {}
    for std, candidates in COLUMN_MAP.items():
        col = next((c for c in candidates if c in raw.columns), None)
        if col is not None:
            out[std] = raw[col]
    missing = [c for c in REQUIRED if c not in out]
    if missing:
        raise ValueError(f"{src}: missing columns for {missing}. Found: {list(raw.columns)}")
    df = pd.DataFrame(out)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    if not pd.api.types.is_numeric_dtype(df["load_mw"]):
        df["load_mw"] = df["load_mw"].astype(str).str.replace(",", "").astype(float)
    df = df.sort_values("timestamp").drop_duplicates("timestamp").reset_index(drop=True)
    num = df.columns.drop("timestamp")
    df[num] = df[num].astype(float).interpolate(limit_direction="both")
    return df


def split(df: pd.DataFrame, test_start: str | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Chronological split. Without ``test_start`` the last 20% is held out."""
    if test_start:
        cut = pd.Timestamp(test_start)
        train, test = df[df.timestamp < cut], df[df.timestamp >= cut]
    else:
        n = int(len(df) * 0.8)
        train, test = df.iloc[:n], df.iloc[n:]
    if len(train) < 48 or len(test) < 48:
        raise ValueError(f"Split at {test_start!r} leaves train={len(train)} test={len(test)} rows")
    return train.reset_index(drop=True), test.reset_index(drop=True)


def day_mean_target(df: pd.DataFrame) -> np.ndarray:
    """The flat level the swarm aims for each hour: that calendar day's mean load.

    This assumes a perfect day-ahead forecast of the daily mean. A next step is
    to replace it with the Phase 2 XGBoost forecast.
    """
    return df.groupby(df.timestamp.dt.date)["load_mw"].transform("mean").to_numpy()


# ----------------------------------------------------------------------------------------------
# Day-ahead forecasts (formal study, docs/formal-study/PREREGISTRATION.md section 3). Both are
# ridge regressions fitted on the training split only, with inputs known at the time of issue.
# Weather inputs are observed reanalysis values standing in for a weather forecast (a limitation).

def _ridge(X: np.ndarray, y: np.ndarray, alpha: float = 1.0):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    reg = alpha * np.eye(Z.shape[1])
    reg[0, 0] = 0.0
    w = np.linalg.solve(Z.T @ Z + reg, Z.T @ y)
    return lambda Xn: np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w


def _onehot(v: np.ndarray, n: int) -> np.ndarray:
    return np.eye(n)[v.astype(int)]


def forecast_day_mean(df: pd.DataFrame, fit_end) -> np.ndarray:
    """Each hour's flat level = a forecast, made at midnight, of that day's mean load.

    Inputs per day: the previous day's mean load, the mean load 7 days earlier, day of week, and
    that day's mean temperature and its square. Fitted on days before ``fit_end`` (training split).
    The first 7 days fall back to the previous day's mean (or the day itself on day one).
    """
    day = df.timestamp.dt.normalize()
    daily = df.groupby(day).agg(load=("load_mw", "mean"), temp=("temp_c", "mean"))
    lag1 = daily.load.shift(1)
    lag7 = daily.load.shift(7)
    dow = daily.index.dayofweek.to_numpy()
    X = np.c_[lag1, lag7, daily.temp, daily.temp ** 2, _onehot(dow, 7)]
    ok = ~np.isnan(X).any(1)
    fit = ok & np.asarray(daily.index < pd.Timestamp(fit_end))
    pred = np.full(len(daily), np.nan)
    pred[ok] = _ridge(X[fit], daily.load.to_numpy()[fit])(X[ok])
    pred = pd.Series(pred, index=daily.index).fillna(lag1).fillna(daily.load)
    return day.map(pred).to_numpy(float)


def forecast_hourly(df: pd.DataFrame, fit_end) -> np.ndarray:
    """Load forecast for every hour from data known up to 24 h earlier (for MPC).

    Inputs: load 24 h and 168 h earlier, hour of day, day of week, temperature and its square.
    Any hour up to 23 h ahead of the issue time has its 24 h lag already observed, so one array
    serves every issue time. The first week falls back to the 24 h lag.
    """
    load = df.load_mw.to_numpy(float)
    l24 = pd.Series(load).shift(24).to_numpy()
    l168 = pd.Series(load).shift(168).to_numpy()
    t = df.temp_c.to_numpy(float)
    X = np.c_[l24, l168, t, t ** 2, _onehot(df.timestamp.dt.hour.to_numpy(), 24),
              _onehot(df.timestamp.dt.dayofweek.to_numpy(), 7)]
    ok = ~np.isnan(X).any(1)
    fit = ok & (df.timestamp < pd.Timestamp(fit_end)).to_numpy()
    out = np.where(np.isnan(l24), load, l24)
    out[ok] = _ridge(X[fit], load[fit])(X[ok])
    return out
