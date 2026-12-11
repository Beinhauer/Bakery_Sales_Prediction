"""Checks for experiment card 3 (Phelgon): card 2 without trend + holiday category x product group.

Card: issues/019-card03-holidays-phelgon.md. Model code: 3_Model/holiday_model.py with
- design_matrix_hol(rows)            -> input columns (99 card-2 columns + 18 holiday x group columns)
- fit_hol(train)                     -> fitted LinearRegression
- predict_hol(model, rows)           -> rows with a `prediction` column, same order
- kaggle_predictions_hol(known, template) -> Kaggle file `id,umsatz`

Checkpoints:
- Features: fixed inputs (99 + 18 = 117), names written out from the decision log (2026-12-01, 2026-12-08),
  no missing values; the holiday columns are 0/1, at most one 1 per row, all 0 on normal days, and a 1 only
  in the row's own product group. Hand-checked validation days from the official calendar and the closed list.
- Fit: an independent refit (numpy least squares) gives the same forecasts. Card 3 cannot require normal days
  to equal card 2 (the holiday columns change the weekday and month effects a little; card, 2026-12-11).
- Predictions, check D: one finite prediction for every validation row (1,841 rows), same order.
- Check 8 (prediction time): changing the sales of the rows being predicted changes no prediction.
- Check C: the Kaggle file has exactly Kaggle's ids.
- Check E (known result): MAPE overall and per group equal the logged values (added after acceptance).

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
sys.path.insert(0, str(ROOT / "3_Model"))
from holiday_model import design_matrix_hol, fit_hol, predict_hol  # noqa: E402
from prepare_data import build_dataset, split_by_time  # noqa: E402

# Decision log 2026-12-08: card 2 without trend = 41 weekday x group + 58 month x group columns.
N_CARD2_NO_TREND = 41 + 58
# Decision log 2026-12-01: special-day categories (reference `normal` left out) x product groups 1-6.
SPECIAL = ["day_before_closed", "holiday_open", "day_after"]
HOL_COLS = [f"hg_{g}_{c}" for g in range(1, 7) for c in SPECIAL]  # 18 columns
# experiments/LOG.md (cards 1 and 2): validation 01.08.2017 - 31.07.2018 has 1,841 rows.
N_VALIDATION_ROWS = 1841
# Hand-checked: German public holidays in Schleswig-Holstein and the closed list (decision 2026-12-01).
HAND_DAYS = {
    "2017-10-03": "holiday_open",  # Tag der Deutschen Einheit, shop open
    "2017-12-24": "day_before_closed",  # 25.12. closed
    "2018-01-02": "day_after",  # Neujahr closed
    "2017-08-15": None,  # not a holiday in Schleswig-Holstein, no closure next to it
}


@pytest.fixture(scope="module")
def data():
    return build_dataset()


@pytest.fixture(scope="module")
def split(data):
    return split_by_time(data)


@pytest.fixture(scope="module")
def model(split):
    train, _ = split
    return fit_hol(train)


@pytest.fixture(scope="module")
def val_pred(split, model):
    _, val = split
    return predict_hol(model, val)


def test_fixed_inputs(split, model):
    """Features: 99 card-2 columns + exactly the 18 holiday columns, same for any rows, no gaps."""
    train, val = split
    full = design_matrix_hol(train)
    assert full.shape[1] == N_CARD2_NO_TREND + len(HOL_COLS) == 117
    assert list(full.columns[-len(HOL_COLS):]) == HOL_COLS
    assert "trend" not in full.columns and not any(c.startswith("hol_") for c in full.columns)
    assert list(design_matrix_hol(val).columns) == list(full.columns)
    assert list(design_matrix_hol(val.head(3)).columns) == list(full.columns)
    assert full.notna().all().all()
    assert list(model.feature_names_in_) == list(full.columns)


def test_holiday_columns_only_on_special_days_and_own_group(data):
    """Features: 0/1, at most one 1 per row, a 1 only in the row's own product group, used in training."""
    hol = design_matrix_hol(data)[HOL_COLS]
    assert set(np.unique(hol.values)) <= {0, 1}
    assert (hol.sum(axis=1) <= 1).all()
    for col in HOL_COLS:
        group = int(col.split("_")[1])
        assert (data.loc[hol[col] == 1, "Warengruppe"] == group).all()
    assert (hol.sum() > 0).sum() >= 17  # all but seasonal bread on an open holiday occur (card 019)


@pytest.mark.parametrize("day", list(HAND_DAYS))
def test_hand_checked_days(data, day):
    """Features: hand-checked days get their category in every product group, and nothing else."""
    rows = data[data["Datum"] == pd.Timestamp(day)]
    assert len(rows) >= 5
    hol = design_matrix_hol(data).loc[rows.index, HOL_COLS]
    category = HAND_DAYS[day]
    for idx, group in zip(rows.index, rows["Warengruppe"]):
        expected = {c: int(category is not None and c == f"hg_{group}_{category}") for c in HOL_COLS}
        assert hol.loc[idx].to_dict() == expected


def test_independent_refit_gives_same_forecasts(split, val_pred):
    """Fit: numpy least squares on the same inputs plus an intercept gives the same validation forecasts."""
    train, val = split
    X = design_matrix_hol(train).to_numpy(float)
    X = np.column_stack([np.ones(len(X)), X])
    coef, *_ = np.linalg.lstsq(X, train["Umsatz"].to_numpy(float), rcond=None)
    Xv = np.column_stack([np.ones(len(val)), design_matrix_hol(val).to_numpy(float)])
    np.testing.assert_allclose(val_pred["prediction"].values, Xv @ coef, atol=1e-6)


def test_validation_predictions_cover_every_row(split, val_pred):
    """Check D: one finite prediction for every one of the 1,841 validation rows, same order, no extra rows."""
    _, val = split
    keys = ["Datum", "Warengruppe"]
    assert len(val_pred) == N_VALIDATION_ROWS
    assert not val_pred.duplicated(keys).any()
    pd.testing.assert_frame_equal(val_pred[keys].reset_index(drop=True), val[keys].reset_index(drop=True))
    assert np.isfinite(val_pred["prediction"]).all()


def test_changing_validation_sales_changes_no_prediction(split, model, val_pred):
    """Check 8 (prediction time): predicting does not read the sales of the rows being predicted."""
    _, val = split
    again = predict_hol(model, val.assign(Umsatz=val["Umsatz"] * 10))
    assert (again["prediction"].values == val_pred["prediction"].values).all()


# Check C (Kaggle file): written out from Kaggle's test.csv (kept outside the repository, decision 2026-12-02).
N_KAGGLE_ROWS = 1830


@pytest.fixture(scope="module")
def template():
    from baseline import KAGGLE_TEMPLATE

    if not KAGGLE_TEMPLATE.exists():
        pytest.skip(f"Kaggle test.csv not found at {KAGGLE_TEMPLATE} (kept outside the repository)")
    return pd.read_csv(KAGGLE_TEMPLATE)


def test_kaggle_ids_equal_template(data, template):
    """Check C: same ids as Kaggle's test.csv (same set, count, no duplicates), no missing values, all > 0."""
    from holiday_model import kaggle_predictions_hol

    sub = kaggle_predictions_hol(data, template)
    assert list(sub.columns) == ["id", "umsatz"]
    assert len(sub) == len(template) == N_KAGGLE_ROWS
    assert sub["id"].is_unique
    assert set(sub["id"]) == set(template["id"])
    assert sub["umsatz"].notna().all()
    assert (sub["umsatz"] > 0).all()


# Check E (known result): validation MAPE as first recorded in experiments/LOG.md (card 3, 2026-12-11),
# accepted by Phelgon (forecast: adopted, finding: accepted).
LOGGED_MAPE = {1: 18.36, 2: 17.81, 3: 20.55, 4: 24.74, 5: 19.22, 6: 51.87}
LOGGED_OVERALL = 21.10


def test_mape_equals_logged_value(val_pred):
    """Check E: overall and per-group validation MAPE equal the values in experiments/LOG.md."""
    ape = (val_pred["Umsatz"] - val_pred["prediction"]).abs() / val_pred["Umsatz"] * 100
    assert ape.mean() == pytest.approx(LOGGED_OVERALL, abs=0.01)
    for group, value in LOGGED_MAPE.items():
        assert ape[val_pred["Warengruppe"] == group].mean() == pytest.approx(value, abs=0.01)
