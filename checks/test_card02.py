"""Checks for experiment card 2, linear regression with weekday x group, month x group and a time trend.

- Inputs: exactly 100 columns in a fixed order (41 weekday x group + 58 month x group + 1 trend),
  the same whichever rows are passed in, no missing values.
- Check D: validation predictions for every (date, group) row of the validation year, no extra rows.
- Check 8 (prediction time): predictions use only the fitted model and the dates/groups of the rows, never
  their sales. The leakage guards themselves are the time split (check 7) and the feature check 8 in
  checks/test_features.py.
- Check C: Kaggle predictions have exactly the ids of Kaggle's test.csv, no missing values, all > 0.
- Without the trend (comparison model for cards 3-9, decision 2026-12-08): 99 inputs, the same checks 8 and D,
  and check E: its MAPE per group equals the values first recorded in experiments/LOG.md.

Expected numbers are written out here from the decision log (2026-11-30, 2026-12-08), not computed
by the pipeline.
Run all checks with: uv run python -m pytest checks
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "0_DataPreparation"))
sys.path.insert(0, str(ROOT / "2_BaselineModel"))
from baseline import KAGGLE_TEMPLATE  # noqa: E402
from linear_model import design_matrix, fit_linear, kaggle_predictions_linear, predict_linear  # noqa: E402
from prepare_data import build_dataset, split_by_time  # noqa: E402

# Decision log: 42 weekday x group columns minus the reference gw_1_Monday (2026-11-30);
# 64 month x group columns minus January in each of the 6 groups, plus one shared trend (2026-12-08).
EXPECTED_N_INPUTS = 41 + 58 + 1

# Check E: known result of the model without the trend, first recorded in experiments/LOG.md
# (card 2, 2026-12-08). Never edited to make a run pass.
LOGGED_NO_TREND_VAL_MAPE = {1: 19.80, 2: 19.11, 3: 21.48, 4: 24.91, 5: 19.61, 6: 55.10}


@pytest.fixture(scope="module")
def data():
    return build_dataset()


@pytest.fixture(scope="module")
def split(data):
    return split_by_time(data)


@pytest.fixture(scope="module")
def val_pred(split):
    train, val = split
    return predict_linear(fit_linear(train), val)


def test_design_fixed_columns(split):
    """Inputs: 100 columns, same names and order for training, validation and a handful of rows."""
    train, val = split
    full = design_matrix(train)
    assert full.shape[1] == EXPECTED_N_INPUTS
    assert "gw_1_Monday" not in full.columns
    assert not [c for c in full.columns if c.startswith("gm_") and c.endswith("_01")]
    assert list(design_matrix(val).columns) == list(full.columns)
    assert list(design_matrix(val.head(3)).columns) == list(full.columns)
    assert full.notna().all().all()


def test_validation_predictions_cover_every_row(split, val_pred):
    """Check D: one finite prediction for every validation row, no extra rows."""
    _, val = split
    keys = ["Datum", "Warengruppe"]
    assert len(val_pred) == len(val)
    assert not val_pred.duplicated(keys).any()
    pd.testing.assert_frame_equal(val_pred[keys].reset_index(drop=True), val[keys].reset_index(drop=True))
    assert np.isfinite(val_pred["prediction"]).all()


def test_changing_validation_sales_changes_no_prediction(split, val_pred):
    """Check 8 (prediction time): predicting does not read the sales of the rows being predicted."""
    train, val = split
    changed = val.copy()
    changed["Umsatz"] = changed["Umsatz"] * 10
    again = predict_linear(fit_linear(train), changed)
    assert (again["prediction"].values == val_pred["prediction"].values).all()


@pytest.fixture(scope="module")
def template():
    if not KAGGLE_TEMPLATE.exists():
        pytest.skip(f"Kaggle test.csv not found at {KAGGLE_TEMPLATE} (kept outside the repository)")
    return pd.read_csv(KAGGLE_TEMPLATE)


@pytest.mark.parametrize("trend", [True, False])
def test_kaggle_ids_equal_template(data, template, trend):
    """Check C: same ids as Kaggle's test.csv (same set, same count, no duplicates), no missing values, all > 0."""
    sub = kaggle_predictions_linear(data, template, trend=trend)
    assert list(sub.columns) == ["id", "umsatz"]
    assert len(sub) == len(template) == 1830
    assert sub["id"].is_unique
    assert set(sub["id"]) == set(template["id"])
    assert sub["umsatz"].notna().all()
    assert (sub["umsatz"] > 0).all()


@pytest.fixture(scope="module")
def no_trend_pred(split):
    train, val = split
    return predict_linear(fit_linear(train, trend=False), val)


def test_no_trend_inputs(split):
    """Without the trend: 99 inputs, the same as with the trend minus `trend`."""
    train, _ = split
    model = fit_linear(train, trend=False)
    assert len(model.feature_names_in_) == EXPECTED_N_INPUTS - 1
    assert list(model.feature_names_in_) == [c for c in design_matrix(train).columns if c != "trend"]


def test_no_trend_predictions_cover_every_row(split, no_trend_pred):
    """Check D without the trend: one finite prediction for every validation row, in the same order."""
    _, val = split
    keys = ["Datum", "Warengruppe"]
    pd.testing.assert_frame_equal(no_trend_pred[keys].reset_index(drop=True), val[keys].reset_index(drop=True))
    assert np.isfinite(no_trend_pred["prediction"]).all()


def test_no_trend_changing_validation_sales_changes_no_prediction(split, no_trend_pred):
    """Check 8 (prediction time) without the trend: predicting does not read the sales of the rows being predicted."""
    train, val = split
    changed = val.assign(Umsatz=val["Umsatz"] * 10)
    again = predict_linear(fit_linear(train, trend=False), changed)
    assert (again["prediction"].values == no_trend_pred["prediction"].values).all()


def test_no_trend_mape_equals_logged_value(no_trend_pred):
    """Check E: MAPE per group of the comparison model (rounded to 2 decimals) equals the value first logged."""
    pred = no_trend_pred
    ape = 100 * (pred["Umsatz"] - pred["prediction"]).abs() / pred["Umsatz"]
    got = ape.groupby(pred["Warengruppe"]).mean().round(2).to_dict()
    assert got == LOGGED_NO_TREND_VAL_MAPE
