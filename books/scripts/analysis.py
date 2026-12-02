"""Shared constants and helpers used by the analysis notebooks.

Every notebook loads the cleaned dataset through `load_trade()`, so the
GCC flag, study window and paths are defined in exactly one place.
"""
from pathlib import Path

import numpy as np
import pandas as pd

BOOKS_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BOOKS_DIR / "data"
CLEAN_DIR = DATA_DIR / "clean"
CLEAN_PARQUET = CLEAN_DIR / "bahrain_imports_exports.parquet"
EVENTS_CSV = CLEAN_DIR / "external_events.csv"
MEDIA_DIR = BOOKS_DIR / "media"
PRESENTATION_DIR = MEDIA_DIR / "presentation"

TRADE_TYPES = ["import", "export", "re-export"]

# Gulf Cooperation Council partners (ISO-2 codes; Bahrain itself is the reporter)
GCC_CODES = ["SA", "AE", "KW", "OM", "QA"]

# Conflict study window: January-September, compared across 2025 and 2026 (YoY).
# 2026 data ends in September, so the same nine months are used for both years.
# The window is split at the start of the Strait of Hormuz blockade (late February / early March 2026):
STUDY_MONTHS = list(range(1, 10))
PERIODS = {
    "Jan–Feb": [1, 2],              # before the blockade
    "Mar–Sep": list(range(3, 10)),  # since the blockade began (not one uniform closure, see notebook 07)
}
BASE_YEAR, CONFLICT_YEAR = 2025, 2026

# Last complete calendar year (2026 covers January-September only)
LAST_FULL_YEAR = 2025


def load_trade() -> pd.DataFrame:
    """Load the cleaned trade records and add a GCC / Non-GCC `region` column."""
    df = pd.read_parquet(CLEAN_PARQUET)
    df["region"] = np.where(df["country_code"].isin(GCC_CODES), "GCC", "Non-GCC")
    return df


def full_years(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only complete calendar years (drops the partial 2026)."""
    return df[df["year"] <= LAST_FULL_YEAR]


def study_window(df: pd.DataFrame) -> pd.DataFrame:
    """Records from February-September of the base and conflict years."""
    return df[df["year"].isin([BASE_YEAR, CONFLICT_YEAR]) & df["month"].isin(STUDY_MONTHS)]


def pct_change(new, old):
    """Percentage change from `old` to `new`."""
    return (new - old) / old * 100


def compare_years(df: pd.DataFrame, by, value: str = "price_bhd", min_base: float = 10_000) -> pd.DataFrame:
    """Sum `value` per group for the base and conflict year, with absolute and % change.

    Returns one row per group with columns: <BASE_YEAR>, <CONFLICT_YEAR>, change, pct_change.
    Groups absent in one year get 0 for that year. pct_change is NaN when the base-year
    value is below `min_base` (default BHD 10,000), where a percentage is not meaningful.
    """
    by = [by] if isinstance(by, str) else list(by)
    out = (
        df.pivot_table(index=by, columns="year", values=value, aggfunc="sum", observed=True)
        .reindex(columns=[BASE_YEAR, CONFLICT_YEAR])
        .fillna(0)
    )
    out.columns.name = None
    out["change"] = out[CONFLICT_YEAR] - out[BASE_YEAR]
    base = out[BASE_YEAR].where(out[BASE_YEAR] >= min_base)
    out["pct_change"] = pct_change(out[CONFLICT_YEAR], base)
    return out.reset_index()


def compare_periods(df: pd.DataFrame, by, value: str = "price_bhd", min_base: float = 10_000) -> pd.DataFrame:
    """% change (YoY) per group for the whole window and for each sub-period in PERIODS.

    Returns one row per group with columns: Jan–Sep, Jan–Feb, Mar–Sep.
    """
    window = study_window(df)
    out = {"Jan–Sep": compare_years(window, by, value, min_base).set_index(by)["pct_change"]}
    for name, months in PERIODS.items():
        part = window[window["month"].isin(months)]
        out[name] = compare_years(part, by, value, min_base).set_index(by)["pct_change"]
    return pd.DataFrame(out)


def to_millions(s):
    """BHD -> BHD millions."""
    return s / 1e6
