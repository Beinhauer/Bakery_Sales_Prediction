"""Feature weekday x product group (decision log, 2026-11-30).

Used by britta-weekday_x_product.ipynb and tested by checks/test_features.py (checks A and 8).
"""

import pandas as pd

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]  # Monday to Sunday
GROUPS = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}
COMBOS = [f"{g}_{w}" for g in GROUPS for w in WEEKDAYS]  # fixed list of all 42 categories
REFERENCE = "gw_1_Monday"  # dropped in models with an intercept


def add_group_weekday(sales):
    """Return a copy of `sales` with the columns `weekday` and `group_weekday` (fixed categories)."""
    out = sales.copy()
    out["weekday"] = pd.Categorical(out["Datum"].dt.day_name(), categories=WEEKDAYS, ordered=True)
    out["group_weekday"] = pd.Categorical(
        out["Warengruppe"].astype(str) + "_" + out["weekday"].astype(str), categories=COMBOS
    )
    return out


def one_hot_group_weekday(df, drop_reference=False):
    """One-hot columns `gw_<group>_<weekday>`: 42 columns, or 41 without the reference."""
    gw = pd.get_dummies(df["group_weekday"], prefix="gw", prefix_sep="_", dtype=int)
    return gw.drop(columns=REFERENCE) if drop_reference else gw
