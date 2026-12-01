"""Feature checks (analysis plan, canvas block 8).

- Checks A and 8 for the feature weekday x product group (0_DataPreparation/group_weekday.py).
- Check G and 8 for the holiday feature and its interaction with the product group
  (0_DataPreparation/holiday_feature.py).

The checks import the same code the notebooks run. Expected categories and hand-checked dates are
written out here, independently of that code.
Run all checks with: uv run pytest checks
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "0_DataPreparation"))
from group_weekday import add_group_weekday, one_hot_group_weekday  # noqa: E402
from holiday_feature import add_holiday_feature, one_hot_group_holiday, one_hot_holiday  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
TRAIN_END = "2017-07-31"  # decision log, split

# Independent source of truth: product groups 1-6 (dataset documentation) x weekdays Monday-Sunday.
EXPECTED_WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
EXPECTED_COMBOS = [f"{g}_{w}" for g in range(1, 7) for w in EXPECTED_WEEKDAYS]


@pytest.fixture(scope="module")
def sales():
    raw = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    return raw[raw["Datum"] != "2014-05-05"].reset_index(drop=True)


@pytest.fixture(scope="module")
def features(sales):
    return add_group_weekday(sales)


def test_fixed_42_categories_monday_to_sunday(features):
    """Check A: exactly the 42 fixed categories, weekdays ordered Monday-Sunday, none missing."""
    assert list(features["weekday"].cat.categories) == EXPECTED_WEEKDAYS
    assert list(features["group_weekday"].cat.categories) == EXPECTED_COMBOS
    assert features["group_weekday"].notna().all()


def test_category_matches_date_and_group(features):
    """Check A: each row's category is its own product group and the weekday of its date."""
    expected = features["Warengruppe"].astype(str) + "_" + features["Datum"].dt.day_name()
    assert (features["group_weekday"].astype(str) == expected).all()


def test_one_hot_exactly_one_per_row(features):
    """Check A: 42 columns in fixed order, exactly one 1 per row; 41 without the reference."""
    full = one_hot_group_weekday(features)
    assert list(full.columns) == [f"gw_{c}" for c in EXPECTED_COMBOS]
    assert (full.sum(axis=1) == 1).all()
    reduced = one_hot_group_weekday(features, drop_reference=True)
    assert reduced.shape[1] == 41 and "gw_1_Monday" not in reduced.columns


def test_every_combination_in_training(features):
    """Check A: every combination occurs in the training period (Jul 2013 - Jul 2017)."""
    train = features[features["Datum"] <= TRAIN_END]
    assert set(EXPECTED_COMBOS) <= set(train["group_weekday"].astype(str))


@pytest.mark.parametrize("planning_sunday", ["2014-03-02", "2016-11-27", "2017-12-31"])
def test_later_sales_change_no_input(sales, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no input of the coming week."""
    changed = sales.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    before = one_hot_group_weekday(add_group_weekday(sales))[week]
    after = one_hot_group_weekday(add_group_weekday(changed))[week]
    assert week.sum() > 0
    pd.testing.assert_frame_equal(before, after)


# ---------------------------------------------------------------------------------------------
# Holiday feature (check G and check 8). Decision draft 2026-12-01, pending team confirmation.
# ---------------------------------------------------------------------------------------------

EXPECTED_HOL_CATS = ["normal", "day_before_closed", "holiday_open", "day_after"]
EXPECTED_HG_COMBOS = [f"{g}_{c}" for g in range(1, 7) for c in EXPECTED_HOL_CATS]

# Hand-checked against the official calendar of Schleswig-Holstein (independent of the code).
HAND_CHECKED = {
    "2017-04-13": "day_before_closed",  # Thursday before Good Friday
    "2017-04-14": "holiday_open",       # Good Friday (shop closed, so no rows; the date alone says holiday)
    "2017-04-15": "day_after",          # Saturday after Good Friday
    "2017-04-17": "holiday_open",       # Easter Monday, shop open
    "2017-05-25": "holiday_open",       # Ascension Day, shop open
    "2017-10-30": "day_before_closed",  # before Reformation Day 2017 (one-off)
    "2017-11-01": "day_after",          # after Reformation Day 2017
    "2017-12-24": "day_before_closed",  # Christmas Eve, before 25.12.
    "2017-12-27": "day_after",          # after 26.12.
    "2017-12-31": "normal",             # New Year's Eve has its own input, so not day_before_closed
    "2018-01-02": "day_after",          # after New Year
    "2018-05-20": "normal",             # before Whit Monday: shop is normally open on Whit Monday
    "2018-10-30": "day_before_closed",  # Kaggle year: Reformation Day permanent from 2018
    "2016-06-15": "normal",             # an ordinary Wednesday
}


@pytest.fixture(scope="module")
def hol_features(sales):
    return add_holiday_feature(sales)


def test_holiday_fixed_categories(hol_features):
    """Check G: exactly the 4 fixed categories in fixed order, and 24 fixed interaction categories."""
    assert list(hol_features["holiday_cat"].cat.categories) == EXPECTED_HOL_CATS
    assert list(hol_features["group_holiday"].cat.categories) == EXPECTED_HG_COMBOS
    assert hol_features["holiday_cat"].notna().all()
    assert hol_features["group_holiday"].notna().all()


def test_holiday_one_hot_exactly_one_per_row(hol_features):
    """Check G: 4 columns, exactly one 1 per row; 3 without the reference hol_normal."""
    full = one_hot_holiday(hol_features)
    assert list(full.columns) == [f"hol_{c}" for c in EXPECTED_HOL_CATS]
    assert (full.sum(axis=1) == 1).all()
    reduced = one_hot_holiday(hol_features, drop_reference=True)
    assert list(reduced.columns) == [f"hol_{c}" for c in EXPECTED_HOL_CATS[1:]]


def test_group_holiday_one_hot_exactly_one_per_row(hol_features):
    """Check G: 24 interaction columns in fixed order, one 1 per row, matching the row's group and category."""
    full = one_hot_group_holiday(hol_features)
    assert list(full.columns) == [f"hg_{c}" for c in EXPECTED_HG_COMBOS]
    assert (full.sum(axis=1) == 1).all()
    expected = "hg_" + hol_features["Warengruppe"].astype(str) + "_" + hol_features["holiday_cat"].astype(str)
    assert (full.idxmax(axis=1) == expected).all()
    special = one_hot_group_holiday(hol_features, drop_normal=True)
    assert special.shape[1] == 18 and not any(c.endswith("_normal") for c in special.columns)


def test_holiday_hand_checked_dates():
    """Check G: known dates get the expected category (also dates without sales rows and the Kaggle year)."""
    dates = pd.DataFrame({"Datum": pd.to_datetime(list(HAND_CHECKED)), "Warengruppe": 1})
    got = add_holiday_feature(dates)["holiday_cat"].astype(str).tolist()
    assert got == list(HAND_CHECKED.values())


@pytest.mark.parametrize("planning_sunday", ["2016-04-24", "2017-04-09", "2017-12-17"])  # weeks with 1 May, Easter, Christmas
def test_holiday_later_sales_change_no_input(sales, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no holiday input of the coming week."""
    changed = sales.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    assert week.sum() > 0
    for encode in (one_hot_holiday, one_hot_group_holiday):
        before = encode(add_holiday_feature(sales))[week]
        after = encode(add_holiday_feature(changed))[week]
        pd.testing.assert_frame_equal(before, after)


@pytest.mark.parametrize("planning_sunday", ["2016-04-24", "2017-04-09", "2017-12-17"])  # weeks with 1 May, Easter, Christmas
def test_holiday_needs_no_other_rows(sales, planning_sunday):
    """Check 8: the inputs of the coming week are the same when every other sales row is deleted.

    This catches a feature that reads "closed" from missing sales rows: whether the shop opens on
    a later day is then taken from the future, not from the calendar.
    """
    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    only_week = sales[week]
    for encode in (one_hot_holiday, one_hot_group_holiday):
        full = encode(add_holiday_feature(sales))[week]
        alone = encode(add_holiday_feature(only_week))
        pd.testing.assert_frame_equal(full, alone)
