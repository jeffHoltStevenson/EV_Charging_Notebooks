"""Charging stations from latest.csv, the file saved by Download_Latest_Data.

The planner and map notebooks use this instead of calling the AFDC API themselves, so every
notebook works from the same snapshot and only Download_Latest_Data needs an API key.

Stations come back as dicts shaped like AFDC API (JSON) records -- station_name, latitude,
ev_connector_types (a list), ev_charging_units (with power_kw per plug), and so on -- so code
written against the API works unchanged.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
import shapely.ops
from pyproj import Transformer

CSV = Path(__file__).with_name("latest.csv")
METERS_PER_MILE = 1609.344
_to_m = Transformer.from_crs("EPSG:4326", "EPSG:5070", always_xy=True).transform   # equal-area metres

# CSV headers whose API field name isn't just the snake_case of the header
_RENAME = {"EV DC Fast Count": "ev_dc_fast_num", "EV On-Site Renewable Source": "ev_renewable_source"}
_INTS = ["ev_level1_evse_num", "ev_level2_evse_num", "ev_dc_fast_num", "id"]


def _snake(header):
    return _RENAME.get(header) or re.sub(r"[^a-z0-9]+", "_", header.lower()).strip("_")


@lru_cache(maxsize=1)
def _table():
    if not CSV.exists():
        raise FileNotFoundError(f"{CSV.name} not found: run the Download_Latest_Data notebook first.")
    df = pd.read_csv(CSV, low_memory=False)
    if "EV Charging Units" not in df.columns:
        raise RuntimeError(f"{CSV.name} is from an older version of Download_Latest_Data without charger "
                           "power. Re-run Download_Latest_Data.")
    df.columns = [_snake(c) for c in df.columns]
    for c in _INTS:
        df[c] = df[c].fillna(0).astype(int)
    return df


def snapshot_date():
    """Most recent 'Updated At' in the file, as a YYYY-MM-DD string."""
    return str(pd.to_datetime(_table()["updated_at"], utc=True).max().date())


def _records(df):
    """DataFrame rows -> API-style dicts (NaN -> None, connector types as a list, charging units parsed)."""
    out = []
    for r in df.astype(object).where(df.notna(), None).to_dict("records"):
        r["ev_connector_types"] = (r["ev_connector_types"] or "").split()
        r["ev_charging_units"] = json.loads(r["ev_charging_units"]) if r["ev_charging_units"] else []
        out.append(r)
    return out


def _select(level=None, states=None, country=None):
    df = _table()
    keep = np.ones(len(df), bool)
    if level in ("2", 2):
        keep &= df.ev_level2_evse_num.to_numpy() > 0
    elif level == "dc_fast":
        keep &= df.ev_dc_fast_num.to_numpy() > 0
    elif level is not None:
        raise ValueError(f"level must be None, '2' or 'dc_fast', not {level!r}")
    if states is not None:
        keep &= df.state.isin([states] if isinstance(states, str) else states).to_numpy()
    if country is not None:
        keep &= (df.country == country).to_numpy()
    return df[keep]


def stations(level=None, states=None, country=None):
    """All stations, optionally only those with Level 2 ('2') or DC fast ('dc_fast') ports, in some states."""
    return _records(_select(level, states, country))


def near_line(line_ll, miles, level=None):
    """Stations within `miles` of a lon/lat LineString, like the API's nearby-route search."""
    df = _select(level)
    pad = miles / 50 + 0.05                                        # degrees; generous bounding-box pre-filter
    x0, y0, x1, y1 = line_ll.bounds
    df = df[df.longitude.between(x0 - pad * 1.6, x1 + pad * 1.6) & df.latitude.between(y0 - pad, y1 + pad)]
    if df.empty:
        return []
    line_m = shapely.ops.transform(_to_m, line_ll)
    pts = shapely.points(*_to_m(df.longitude.to_numpy(), df.latitude.to_numpy()))
    d = shapely.distance(pts, line_m) / METERS_PER_MILE
    return _records(df[d <= miles])


def near_point(lat, lon, miles, level=None):
    """Stations within `miles` of a point, nearest first, each with a 'distance' (miles) like the API's nearest search."""
    df = _select(level)
    d = np.hypot((df.latitude.to_numpy() - lat) * 69.0,
                 (df.longitude.to_numpy() - lon) * 69.0 * np.cos(np.radians(lat)))
    df = df.assign(distance=d.round(2))
    return _records(df[d <= miles].sort_values("distance"))

