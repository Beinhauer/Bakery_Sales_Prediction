"""Features month x product group and the shared time trend (experiment card 2, decision 2026-12-08).

Used by 2_BaselineModel/linear_model.py and tested by checks/test_features.py (card 2 checks and check 8).

Both come from the date alone, so they are known in advance for any horizon.
"""

import pandas as pd

GROUPS = [1, 2, 3, 4, 5, 6]
SEASONAL_BREAD_MONTHS = [1, 10, 11, 12]  # seasonal bread (6) is only sold Oct-Jan (glossary)
COMBOS = [f"{g}_{m:02d}" for g in GROUPS for m in (SEASONAL_BREAD_MONTHS if g == 6 else range(1, 13))]  # 64
REFERENCES = [f"gm_{g}_01" for g in GROUPS]  # January in every group, dropped next to weekday x group
TREND_START = pd.Timestamp("2013-07-01")  # first sales day


def add_group_month(sales):
    """Return a copy of `sales` with the column `group_month` (fixed categories, e.g. `3_07`)."""
    out = sales.copy()
    out["group_month"] = pd.Categorical(
        out["Warengruppe"].astype(str) + "_" + out["Datum"].dt.strftime("%m"), categories=COMBOS
    )
    return out


def one_hot_group_month(df, drop_reference=False):
    """One-hot columns `gm_<group>_<month>`: 64 columns, or 58 without the January references.

    Stops with an error if a row has no category (e.g. seasonal bread outside Oct-Jan): it would otherwise
    get all-zero month columns and silently be forecast as January.
    """
    if df["group_month"].isna().any():
        bad = df.loc[df["group_month"].isna(), ["Datum", "Warengruppe"]]
        raise ValueError(f"{len(bad)} rows have no (group, month) category:\n{bad.head()}")
    gm = pd.get_dummies(df["group_month"], prefix="gm", prefix_sep="_", dtype=int)
    return gm.drop(columns=REFERENCES) if drop_reference else gm


def add_time_trend(df):
    """Return a copy of `df` with `trend` = years since 01.07.2013 (days / 365.25), shared by all groups."""
    out = df.copy()
    out["trend"] = (out["Datum"] - TREND_START).dt.days / 365.25
    return out
