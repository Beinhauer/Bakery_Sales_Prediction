"""Checks for experiment card 7 (Mercy): card 2 without trend + temperature x product group.

Card: issues/017-card07-temperature-mercy.md. Model code (to be written): 3_Model/temperature_model.py with
- design_matrix_temp(rows, version) -> input columns, version "line" or "bands"
- fit_temp(train, version)          -> fitted LinearRegression
- predict_temp(model, rows)         -> rows with a `prediction` column, same order

Checkpoints:
- Features: fixed inputs (99 card-2 columns + 2 straight-line or 6 band columns), names written out from the
  decision log (2026-11-30, 2026-12-01, 2026-12-08), no missing values; hand-checked temperature value.
- Predictions, check D: one finite prediction for every validation row (1,841 rows, experiments/LOG.md), same order.
- Check 8 (prediction time): changing the sales of the rows being predicted changes no prediction.
- Unchanged groups: the temperature columns are 0 outside croissants (3) and confectionery (4) and every group
  has its own weekday and month inputs, so bread, rolls, cakes and seasonal bread must get the same forecasts
  as card 2 without trend.
- Check E (known result) is added only after the result is accepted, as in card 2.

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
from linear_model import fit_linear, predict_linear  # noqa: E402
from prepare_data import build_dataset, split_by_time  # noqa: E402
from temperature_model import design_matrix_temp, fit_temp, predict_temp  # noqa: E402

# Decision log 2026-12-08: card 2 without trend = 41 weekday x group + 58 month x group columns.
N_CARD2_NO_TREND = 41 + 58
# Decision log 2026-12-01: straight line for croissants and confectionery; bands without the reference `cold`.
LINE_COLS = ["temp_x_croissants", "temp_x_confectionery"]
BAND_COLS = [
    "tb_croissants_mild", "tb_croissants_warm", "tb_croissants_hot",
    "tb_confectionery_mild", "tb_confectionery_warm", "tb_confectionery_hot",
]
EXTRA_COLS = {"line": LINE_COLS, "bands": BAND_COLS}
# experiments/LOG.md (card 1 and card 2): validation 01.08.2017 - 31.07.2018 has 1,841 rows.
N_VALIDATION_ROWS = 1841
# Hand-checked from the raw weather file (checks/test_features.py): 03.07.2017 = 18.625 °C -> band `warm`.
HAND_DAY, HAND_TEMP = pd.Timestamp("2017-07-03"), 18.625
UNCHANGED_GROUPS = [1, 2, 5, 6]  # bread, rolls, cakes, seasonal bread
VERSIONS = ["line", "bands"]


@pytest.fixture(scope="module")
def split():
    return split_by_time(build_dataset())


@pytest.fixture(scope="module")
def card2_pred(split):
    train, val = split
    return predict_linear(fit_linear(train, trend=False), val)


@pytest.fixture(scope="module", params=VERSIONS)
def version(request):
    return request.param


@pytest.fixture(scope="module")
def model(split, version):
    train, _ = split
    return fit_temp(train, version)


@pytest.fixture(scope="module")
def val_pred(split, model):
    _, val = split
    return predict_temp(model, val)


def test_fixed_inputs(split, version, model):
    """Features: 99 card-2 columns + exactly the temperature columns of this version, same for any rows, no gaps."""
    train, val = split
    full = design_matrix_temp(train, version)
    assert full.shape[1] == N_CARD2_NO_TREND + len(EXTRA_COLS[version])
    assert list(full.columns[-len(EXTRA_COLS[version]):]) == EXTRA_COLS[version]
    assert "trend" not in full.columns
    assert not [c for c in full.columns if c.endswith("_cold")]
    assert list(design_matrix_temp(val, version).columns) == list(full.columns)
    assert list(design_matrix_temp(val.head(3), version).columns) == list(full.columns)
    assert full.notna().all().all()
    assert list(model.feature_names_in_) == list(full.columns)


def test_temperature_columns_zero_outside_focus_groups(split, version):
    """Features: the temperature columns are 0 on bread, rolls, cakes and seasonal bread."""
    train, _ = split
    X = design_matrix_temp(train, version)
    other = train["Warengruppe"].isin(UNCHANGED_GROUPS).values
    assert (X.loc[other, EXTRA_COLS[version]] == 0).all().all()


def test_hand_checked_day(split):
    """Features: on 03.07.2017 (18.625 °C) croissants get 18.625 in the line version and `warm` in the bands."""
    train, _ = split
    row = train[(train["Datum"] == HAND_DAY) & (train["Warengruppe"] == 3)].index
    assert len(row) == 1
    line = design_matrix_temp(train, "line").loc[row[0]]
    assert line["temp_x_croissants"] == pytest.approx(HAND_TEMP)
    assert line["temp_x_confectionery"] == 0
    bands = design_matrix_temp(train, "bands").loc[row[0], BAND_COLS]
    assert bands.to_dict() == {c: int(c == "tb_croissants_warm") for c in BAND_COLS}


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
    again = predict_temp(model, val.assign(Umsatz=val["Umsatz"] * 10))
    assert (again["prediction"].values == val_pred["prediction"].values).all()


def test_other_groups_same_as_card2(val_pred, card2_pred):
    """Bread, rolls, cakes and seasonal bread: the same forecasts as card 2 without trend (to rounding)."""
    keep = val_pred["Warengruppe"].isin(UNCHANGED_GROUPS).values
    assert keep.sum() > 0
    np.testing.assert_allclose(
        val_pred.loc[keep, "prediction"].values, card2_pred.loc[keep, "prediction"].values, atol=1e-6
    )


# Check C (Kaggle file): written out from Kaggle's test.csv (kept outside the repository, decision 2026-12-02).
N_KAGGLE_ROWS = 1830


@pytest.fixture(scope="module")
def template():
    from baseline import KAGGLE_TEMPLATE

    if not KAGGLE_TEMPLATE.exists():
        pytest.skip(f"Kaggle test.csv not found at {KAGGLE_TEMPLATE} (kept outside the repository)")
    return pd.read_csv(KAGGLE_TEMPLATE)


@pytest.fixture(scope="module")
def known():
    return build_dataset()


def test_kaggle_ids_equal_template(known, template, version):
    """Check C: same ids as Kaggle's test.csv (same set, count, no duplicates), no missing values, all > 0."""
    from temperature_model import kaggle_predictions_temp

    sub = kaggle_predictions_temp(known, template, version)
    assert list(sub.columns) == ["id", "umsatz"]
    assert len(sub) == len(template) == N_KAGGLE_ROWS
    assert sub["id"].is_unique
    assert set(sub["id"]) == set(template["id"])
    assert sub["umsatz"].notna().all()
    assert (sub["umsatz"] > 0).all()
