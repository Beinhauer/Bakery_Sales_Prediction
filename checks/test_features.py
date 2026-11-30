"""Checks A and 8 (analysis plan, canvas block 8) for the feature weekday x product group.

The feature code lives in 0_DataPreparation/group_weekday.py, so these checks test the same code
the notebook runs. The expected categories are written out here, independently of that code.
Run all checks with: uv run pytest checks
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "0_DataPreparation"))
from group_weekday import add_group_weekday, one_hot_group_weekday  # noqa: E402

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
