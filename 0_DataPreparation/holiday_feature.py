"""Feature: public holiday category, plus its interaction with the product group.

Used by phelgon-holiday-feature.ipynb and tested by checks/test_features.py.

Every date gets exactly one of 4 fixed categories (in this order):
- normal             : none of the below (also 31.12., which has its own New Year's Eve input)
- day_before_closed  : the next day is a public holiday on which the shop closes
- holiday_open       : the day is a public holiday; sales rows only exist when the shop is open
- day_after          : the previous day was a public holiday on which the shop closes
If two apply, the first one in this priority wins: holiday_open > day_before_closed > day_after.

The category depends on the date only (calendar + fixed list of closed holidays), never on the
sales data. That keeps it known in advance (canvas block 6) and lets it work for the Kaggle year.
"""

import holidays
import pandas as pd

CATEGORIES = ["normal", "day_before_closed", "holiday_open", "day_after"]  # fixed order
REFERENCE = "hol_normal"  # dropped in models with an intercept

# Holidays on which the shop closes. Read from the training years (Jul 2013 - Jul 2017):
# closed on every one of these, except 1 May 2016 (a Sunday, open). Stands in for the manager's
# closing plan. Not on this list (shop open): Ostermontag, Christi Himmelfahrt, Pfingstmontag
# (closed once, 2018-05-21), Tag der Deutschen Einheit.
CLOSED_HOLIDAYS = {
    "Neujahr",
    "Karfreitag",
    "Erster Mai",
    "Erster Weihnachtstag",
    "Zweiter Weihnachtstag",
    # One-off in 2017, permanent in Schleswig-Holstein from 2018. Not in the training years: kept
    # because the closure is known in advance from the manager's plan (DECISIONS.md 2026-12-01).
    "Reformationstag",
}

GROUPS = [1, 2, 3, 4, 5, 6]
COMBOS = [f"{g}_{c}" for g in GROUPS for c in CATEGORIES]  # fixed list of all 24 interaction categories


def _holiday_calendar(dates):
    """Public holidays of Schleswig-Holstein for all years touched by `dates` (plus one either side)."""
    years = range(dates.dt.year.min() - 1, dates.dt.year.max() + 2)
    # language="de": names must match CLOSED_HOLIDAYS; without it the names follow the computer's locale
    return holidays.Germany(subdiv="SH", years=years, language="de")


def holiday_category(dates):
    """Return the holiday category (fixed categorical) for a Series of dates."""
    dates = pd.to_datetime(dates)
    cal = _holiday_calendar(dates)
    one_day = pd.Timedelta(days=1)

    is_holiday = dates.map(lambda d: d in cal)
    next_closed = (dates + one_day).map(lambda d: cal.get(d) in CLOSED_HOLIDAYS)
    prev_closed = (dates - one_day).map(lambda d: cal.get(d) in CLOSED_HOLIDAYS)
    new_years_eve = (dates.dt.month == 12) & (dates.dt.day == 31)

    cat = pd.Series("normal", index=dates.index)
    cat[prev_closed] = "day_after"
    cat[next_closed & ~new_years_eve] = "day_before_closed"
    cat[is_holiday] = "holiday_open"  # highest priority, set last
    return pd.Categorical(cat, categories=CATEGORIES)


def add_holiday_feature(sales):
    """Return a copy of `sales` with `holiday_cat` and `group_holiday` (both fixed categoricals)."""
    out = sales.copy()
    out["holiday_cat"] = holiday_category(out["Datum"])
    out["group_holiday"] = pd.Categorical(
        out["Warengruppe"].astype(str) + "_" + out["holiday_cat"].astype(str), categories=COMBOS
    )
    return out


def one_hot_holiday(df, drop_reference=False):
    """One-hot columns `hol_<category>`: 4 columns, or 3 without the reference `hol_normal`."""
    oh = pd.get_dummies(df["holiday_cat"], prefix="hol", prefix_sep="_", dtype=int)
    return oh.drop(columns=REFERENCE) if drop_reference else oh


def one_hot_group_holiday(df, drop_normal=False):
    """Interaction columns `hg_<group>_<category>`: 24 columns, exactly one 1 per row.

    With `drop_normal=True` only the 18 "special day x group" columns are kept. Use that version
    next to the weekday x product group columns: the `_normal` columns would repeat the product
    group information that those columns already contain (perfect collinearity in a linear model).
    """
    oh = pd.get_dummies(df["group_holiday"], prefix="hg", prefix_sep="_", dtype=int)
    return oh[[c for c in oh.columns if not c.endswith("_normal")]] if drop_normal else oh
