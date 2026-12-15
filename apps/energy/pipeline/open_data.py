"""Build the multi-year grid datasets of the formal study from open sources (no API keys).

    python apps/energy/pipeline/open_data.py ercot_coast   # ERCOT COAST 2018-2024 + Houston weather
    python apps/energy/pipeline/open_data.py ieso_ontario  # Ontario Demand 2015-2025 + Toronto weather

Sources (see docs/formal-study/PREREGISTRATION.md, section 2):

* ERCOT "Hourly Load Data Archives" (native load by weather zone): one zip per year, linked from
  https://www.ercot.com/gridinfo/load/load_hist. Hour ending, Central prevailing time (with DST).
* IESO public reports, ``PUB_Demand_<year>.csv``: hour ending 1-24, Eastern Standard Time all year.
* Open-Meteo historical weather API (ERA5-based reanalysis, CC BY 4.0): shortwave, direct normal and
  diffuse radiation, temperature at 2 m and wind at 10 m, fetched in UTC and shifted to each grid's clock.

Output: ``apps/energy/data/open/<region>.csv`` with columns
``timestamp, load_mw, ghi, dni, dhi, temp_c, wind_ms``. ``timestamp`` is the START of the hour, local
clock of the grid operator (so a day has hours 0-23). Processing follows the pre-registration: the
duplicated autumn DST hour is averaged, the missing spring hour and gaps of up to 3 hours are
interpolated, and longer gaps are left empty (the loader drops those days from evaluation).
``SHA256SUMS`` in the same folder lists a checksum per file.

ercot.com is not reachable from the cloud chat container, so this runs in GitHub Actions
(.github/workflows/data.yml); the IESO part also runs locally.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "apps" / "energy" / "data" / "open"
UA = {"User-Agent": "swarm-intelligence-research-data-builder/1.0"}

REGIONS = {
    "ercot_coast": {"years": range(2018, 2025), "lat": 29.76, "lon": -95.37, "tz": "America/Chicago"},
    # IESO reports in Eastern Standard Time all year: a fixed UTC-5 clock.
    "ieso_ontario": {"years": range(2015, 2026), "lat": 43.65, "lon": -79.38, "tz": "Etc/GMT+5"},
}


def _get(url: str, tries: int = 4) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:  # network hiccups: back off and retry
            if i == tries - 1:
                raise RuntimeError(f"{url}: {e}") from e
            time.sleep(2 ** (i + 1))
    raise AssertionError


# ------------------------------------------------------------------ load

def ercot_links() -> dict[int, str]:
    html = _get("https://www.ercot.com/gridinfo/load/load_hist").decode("utf-8", "replace")
    links = {}
    for href in re.findall(r'href="([^"]+)"', html):
        m = re.search(r"native_?load_(\d{4})", href, re.I)
        if m and re.search(r"\.(zip|xlsx?)$", href, re.I):
            links[int(m.group(1))] = href if href.startswith("http") else "https://www.ercot.com" + href
    return links


def _read_ercot_table(blob: bytes, name: str) -> pd.DataFrame:
    if name.lower().endswith(".zip"):
        z = zipfile.ZipFile(io.BytesIO(blob))
        inner = next(n for n in z.namelist() if re.search(r"\.(xlsx?|csv)$", n, re.I))
        return _read_ercot_table(z.read(inner), inner)
    if name.lower().endswith(".csv"):
        return pd.read_csv(io.BytesIO(blob))
    return pd.read_excel(io.BytesIO(blob))


def ercot_year(year: int, url: str) -> pd.Series:
    df = _read_ercot_table(_get(url), url)
    df.columns = [str(c).strip() for c in df.columns]
    hcol = next(c for c in df.columns if re.sub(r"[\s_]", "", c).lower() in ("hourending", "hour_ending", "time"))
    zcol = next(c for c in df.columns if c.upper() == "COAST")
    raw = df[hcol]
    if pd.api.types.is_datetime64_any_dtype(raw):
        he = pd.to_datetime(raw)
    else:
        s = raw.astype(str).str.replace("DST", "", regex=False).str.replace("*", "", regex=False).str.strip()
        midnight = s.str.contains("24:00")
        s = s.str.replace("24:00", "00:00", regex=False)
        he = pd.to_datetime(s, format="mixed")
        he[midnight] += pd.Timedelta(days=1)
    load = pd.to_numeric(df[zcol].astype(str).str.replace(",", ""), errors="coerce")
    start = he - pd.Timedelta(hours=1)  # hour ending -> start of the hour
    out = pd.Series(load.to_numpy(), index=start).groupby(level=0).mean()  # duplicated DST hour: average
    return out[out.index.year == year]


def ieso_year(year: int) -> pd.Series:
    text = _get(f"https://reports-public.ieso.ca/public/Demand/PUB_Demand_{year}.csv").decode("utf-8", "replace")
    lines = [l for l in text.splitlines() if l and not l.startswith("\\")]
    df = pd.read_csv(io.StringIO("\n".join(lines)))
    df.columns = [c.strip() for c in df.columns]
    start = pd.to_datetime(df["Date"]) + pd.to_timedelta(df["Hour"].astype(int) - 1, unit="h")
    return pd.Series(df["Ontario Demand"].astype(float).to_numpy(), index=start).groupby(level=0).mean()


# ------------------------------------------------------------------ weather

def weather(lat: float, lon: float, tz: str, start: str, end: str) -> pd.DataFrame:
    """Open-Meteo hourly reanalysis in UTC, shifted to the grid's clock, as hour-start timestamps.

    Open-Meteo radiation is the mean over the preceding hour, so the value stamped at UTC hour h+1
    describes hour h; it is moved back one hour to match the load's hour-start convention.
    """
    vars_ = "temperature_2m,wind_speed_10m,shortwave_radiation,direct_normal_irradiance,diffuse_radiation"
    frames = []
    s0, e0 = pd.Timestamp(start) - pd.Timedelta(days=1), pd.Timestamp(end) + pd.Timedelta(days=1)
    for y in range(s0.year, e0.year + 1):  # one request per year keeps responses small
        a, b = max(s0, pd.Timestamp(f"{y}-01-01")), min(e0, pd.Timestamp(f"{y}-12-31"))
        url = ("https://archive-api.open-meteo.com/v1/archive?"
               f"latitude={lat}&longitude={lon}&start_date={a:%Y-%m-%d}&end_date={b:%Y-%m-%d}"
               f"&hourly={vars_}&wind_speed_unit=ms&timezone=GMT")
        h = json.loads(_get(url))["hourly"]
        frames.append(pd.DataFrame(h))
        time.sleep(1.0)  # be polite to the free API
    w = pd.concat(frames, ignore_index=True)
    t = pd.to_datetime(w.pop("time")).dt.tz_localize("UTC").dt.tz_convert(tz).dt.tz_localize(None)
    w.index = t - pd.Timedelta(hours=1)
    w = w.rename(columns={"temperature_2m": "temp_c", "wind_speed_10m": "wind_ms", "shortwave_radiation": "ghi",
                          "direct_normal_irradiance": "dni", "diffuse_radiation": "dhi"})
    return w.groupby(level=0).mean()


# ------------------------------------------------------------------ build

def _fill(s: pd.Series, limit: int = 3) -> pd.Series:
    """Interpolate gaps of at most ``limit`` hours; longer gaps stay empty."""
    isna = s.isna()
    run = isna.groupby((~isna).cumsum()).transform("sum")
    filled = s.interpolate(limit_area="inside")
    return filled.where(~isna | (run <= limit))


def build(region: str) -> Path:
    spec = REGIONS[region]
    years = list(spec["years"])
    if region == "ercot_coast":
        links = ercot_links()
        missing = [y for y in years if y not in links]
        if missing:
            raise RuntimeError(f"no ERCOT archive link for {missing}; found {sorted(links)}")
        load = pd.concat([ercot_year(y, links[y]) for y in years])
    else:
        load = pd.concat([ieso_year(y) for y in years])
    idx = pd.date_range(f"{years[0]}-01-01", f"{years[-1]}-12-31 23:00", freq="h")
    load = load[~load.index.duplicated()].reindex(idx)
    w = weather(spec["lat"], spec["lon"], spec["tz"], str(idx[0].date()), str(idx[-1].date()))
    w = w[~w.index.duplicated()].reindex(idx)
    df = pd.DataFrame({"load_mw": _fill(load)}, index=idx).join(w.apply(_fill))
    df.index.name = "timestamp"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{region}.csv"
    df.reset_index().to_csv(path, index=False, float_format="%.2f", date_format="%Y-%m-%d %H:%M")
    report = {"region": region, "rows": len(df), "first": str(idx[0]), "last": str(idx[-1]),
              "missing_load_hours": int(df.load_mw.isna().sum()),
              "missing_weather_hours": int(df[["ghi", "temp_c", "wind_ms"]].isna().any(axis=1).sum()),
              "days_with_gaps": int(df.load_mw.isna().groupby(df.index.date).any().sum()),
              "load_mw_mean": float(np.nanmean(df.load_mw)), "load_mw_max": float(np.nanmax(df.load_mw))}
    (OUT / f"{region}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))
    return path


def checksums() -> None:
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(OUT.glob("*.csv"))]
    (OUT / "SHA256SUMS").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    for r in sys.argv[1:] or list(REGIONS):
        build(r)
    checksums()
