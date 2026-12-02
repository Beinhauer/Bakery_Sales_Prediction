"""Checks for experiment card 1, the end-to-end baseline (analysis plan, canvas block 8).

- Check 5: row counts after the join and cleaning; Kiel Week only 0/1 with 223 rows.
- Check 7: split without overlap: training < validation < test (Kaggle year).
- Check 8: changing validation-year sales changes no validation prediction (averages from training only).
- Check 9: a baseline prediction for every product group, all > 0.
- Check 10: weekdays ordered Monday-Sunday in the weekday table.
- Check C: Kaggle predictions have exactly the ids of Kaggle's test.csv, no missing values, all > 0.
- Check D: validation predictions for every (date, group) row of the validation year, no extra rows.
- Check E: baseline MAPE per group equals the values first recorded in experiments/LOG.md.
- Check F: metrics are refused on rows outside the validation year.

Expected numbers are written out here from independent sources (raw files, dataset documentation,
decision log), not computed by the pipeline.
Run all checks with: uv run python -m pytest checks
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "0_DataPreparation"))
sys.path.insert(0, str(ROOT / "2_BaselineModel"))
from baseline import (  # noqa: E402
    KAGGLE_TEMPLATE,
    fit_baseline,
    kaggle_predictions,
    mape_by,
    predict_baseline,
    validation_metrics,
)
from prepare_data import build_dataset, split_by_time  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"

# Decision log, 2026-12-01 (split confirmed)
TRAIN_END = pd.Timestamp("2017-07-31")
VAL_START, VAL_END = pd.Timestamp("2017-08-01"), pd.Timestamp("2018-07-31")
TEST_START = pd.Timestamp("2018-08-01")
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Check E: known result, first recorded in experiments/LOG.md (card 1, 2026-12-02). Never edited to make a run pass.
LOGGED_VAL_MAPE = {1: 19.93, 2: 18.74, 3: 21.01, 4: 25.45, 5: 19.58, 6: 54.31}


@pytest.fixture(scope="module")
def data():
    return build_dataset()


@pytest.fixture(scope="module")
def split(data):
    return split_by_time(data)


@pytest.fixture(scope="module")
def val_pred(split):
    train, val = split
    return predict_baseline(fit_baseline(train), val)


def test_row_counts_after_join_and_cleaning(data):
    """Check 5: 9,334 sales rows kept by the left join, 9,329 after removing 2014-05-05; Kiel Week 0/1, 223 rows."""
    assert len(data) == 9329
    assert not (data["Datum"] == "2014-05-05").any()
    assert not data.duplicated(["Datum", "Warengruppe"]).any()
    assert set(data["KielerWoche"].unique()) == {0, 1}
    assert (data["KielerWoche"] == 1).sum() == 223


def test_split_without_overlap(split):
    """Check 7: training ends 31.07.2017, validation covers 01.08.2017-31.07.2018, both before the Kaggle year."""
    train, val = split
    assert train["Datum"].max() == TRAIN_END
    assert val["Datum"].min() == VAL_START and val["Datum"].max() == VAL_END
    assert train["Datum"].max() < val["Datum"].min()
    assert val["Datum"].max() < TEST_START


def test_baseline_for_every_group(val_pred):
    """Check 9: every product group 1-6 gets predictions; no missing values; all > 0."""
    assert set(val_pred["Warengruppe"]) == {1, 2, 3, 4, 5, 6}
    assert val_pred["prediction"].notna().all()
    assert (val_pred["prediction"] > 0).all()


def test_validation_predictions_cover_every_row(split, val_pred):
    """Check D: exactly one prediction per (date, group) row of the validation year, no extra rows.

    The expected row count is counted directly in the raw sales file, independently of the pipeline
    (no row of the validation year is removed by the data decisions).
    """
    _, val = split
    keys = ["Datum", "Warengruppe"]
    raw = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    assert len(val_pred) == raw["Datum"].between(VAL_START, VAL_END).sum()
    assert len(val_pred) == len(val)
    assert not val_pred.duplicated(keys).any()
    pd.testing.assert_frame_equal(
        val_pred[keys].sort_values(keys).reset_index(drop=True), val[keys].sort_values(keys).reset_index(drop=True)
    )


def test_changing_validation_sales_changes_no_prediction(split, val_pred):
    """Check 8: the averages come from training only, so validation-year sales cannot change a prediction."""
    train, val = split
    changed = val.copy()
    changed["Umsatz"] = changed["Umsatz"] * 10
    again = predict_baseline(fit_baseline(train), changed)
    assert (again["prediction"].values == val_pred["prediction"].values).all()


def test_weekday_table_monday_to_sunday(val_pred):
    """Check 10: the MAPE table per weekday is ordered Monday to Sunday."""
    table = mape_by(val_pred, "weekday")
    assert list(table.index) == WEEKDAYS


def test_metrics_refused_outside_validation(split):
    """Check F: metrics are only computed on validation-year rows."""
    train, _ = split
    model = fit_baseline(train)
    with pytest.raises(ValueError):
        validation_metrics(predict_baseline(model, train.tail(50)))


def test_baseline_mape_equals_logged_value(val_pred):
    """Check E: the baseline MAPE per group (rounded to 2 decimals) equals the value first logged."""
    assert LOGGED_VAL_MAPE, "No baseline MAPE recorded yet: log the first card-1 run in experiments/LOG.md"
    got = mape_by(val_pred, "Warengruppe").round(2).to_dict()
    assert got == LOGGED_VAL_MAPE


@pytest.fixture(scope="module")
def template():
    if not KAGGLE_TEMPLATE.exists():
        pytest.skip(f"Kaggle test.csv not found at {KAGGLE_TEMPLATE} (kept outside the repository)")
    return pd.read_csv(KAGGLE_TEMPLATE)


def test_kaggle_ids_equal_template(data, template):
    """Check C: same ids as Kaggle's test.csv (same set, same count, no duplicates), no missing values, all > 0."""
    sub = kaggle_predictions(data, template)
    assert list(sub.columns) == ["id", "umsatz"]
    assert len(sub) == len(template) == 1830
    assert sub["id"].is_unique
    assert set(sub["id"]) == set(template["id"])
    assert sub["umsatz"].notna().all()
    assert (sub["umsatz"] > 0).all()
