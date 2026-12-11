"""Checks for experiment card 8 (Britta): card 2 without trend + sunny days x cakes.

Card: issues/018-card08-sun-cakes-britta.md. Model code: 3_Model/sun_model.py with
- design_matrix_sun(rows, version) -> input columns, version "flag" or "halves"
- fit_sun(train, version)          -> fitted LinearRegression
- predict_sun(model, rows)         -> rows with a `prediction` column, same order
- kaggle_predictions_sun(known, template, version) -> Kaggle file `id,umsatz`

Checkpoints:
- Features: fixed inputs (99 card-2 columns + 1 flag or 2 half-year columns), names written out from the
  decision log (2026-12-08, 2026-12-11), no missing values.
- Features: the flag is 0/1, non-zero only on cake rows, 1 exactly when filled cloud cover <= 2 octas (glossary);
  the two half-year columns add up to the flag and are 0 outside their months. Hand-checked days from the raw
  weather file, including two days without a weather row (filled by linear interpolation, decision 2026-11-18).
- Predictions, check D: one finite prediction for every validation row (1,841 rows, experiments/LOG.md), same order.
- Check 8 (prediction time): changing the sales of the rows being predicted changes no prediction.
- Unchanged groups: the new columns are 0 outside cakes (5) and every group has its own weekday and month
  inputs, so the other five groups must get the same forecasts as card 2 without trend.
- Check C: the Kaggle file has exactly Kaggle's ids.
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
from sun_model import design_matrix_sun, fit_sun, predict_sun  # noqa: E402

# Decision log 2026-12-08: card 2 without trend = 41 weekday x group + 58 month x group columns.
N_CARD2_NO_TREND = 41 + 58
# Decision log 2026-12-11: (a) one flag; (b) split into Sep-Feb (autumn + winter) and Mar-Aug (spring + summer).
FLAG_COLS = ["sun_x_cakes"]
HALF_COLS = ["sun_x_cakes_sep_feb", "sun_x_cakes_mar_aug"]
EXTRA_COLS = {"flag": FLAG_COLS, "halves": HALF_COLS}
SEP_FEB = [9, 10, 11, 12, 1, 2]
CAKES = 5
SUNNY_MAX_OCTAS = 2  # glossary: sunny day = Bewoelkung <= 2
# experiments/LOG.md (card 1 and card 2): validation 01.08.2017 - 31.07.2018 has 1,841 rows.
N_VALIDATION_ROWS = 1841
# Hand-checked from the raw wetter.csv: date -> (sunny, half-year column). 04./05.10.2017 have no weather row;
# filled between 03.10. (5 octas) and 06.10. (1 octa): 3.67 -> 4 and 2.33 -> 2.
HAND_DAYS = {
    "2016-06-06": (1, "sun_x_cakes_mar_aug"),  # 1 octa, June
    "2017-01-16": (1, "sun_x_cakes_sep_feb"),  # 0 octas, January
    "2017-01-15": (0, None),  # 5 octas
    "2017-10-04": (0, None),  # no weather row, filled to 4
    "2017-10-05": (1, "sun_x_cakes_sep_feb"),  # no weather row, filled to 2
}
OTHER_GROUPS = [1, 2, 3, 4, 6]
VERSIONS = ["flag", "halves"]


@pytest.fixture(scope="module")
def data():
    return build_dataset()


@pytest.fixture(scope="module")
def split(data):
    return split_by_time(data)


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
    return fit_sun(train, version)


@pytest.fixture(scope="module")
def val_pred(split, model):
    _, val = split
    return predict_sun(model, val)


def test_fixed_inputs(split, version, model):
    """Features: 99 card-2 columns + exactly the sun columns of this version, same for any rows, no gaps."""
    train, val = split
    full = design_matrix_sun(train, version)
    assert full.shape[1] == N_CARD2_NO_TREND + len(EXTRA_COLS[version])
    assert list(full.columns[-len(EXTRA_COLS[version]):]) == EXTRA_COLS[version]
    assert "trend" not in full.columns
    assert list(design_matrix_sun(val, version).columns) == list(full.columns)
    assert list(design_matrix_sun(val.head(3), version).columns) == list(full.columns)
    assert full.notna().all().all()
    assert list(model.feature_names_in_) == list(full.columns)


def test_flag_is_sunny_cakes_only(data):
    """Features: the flag is 0/1, 0 outside cakes, and on cakes 1 exactly when filled cloud cover <= 2."""
    flag = design_matrix_sun(data, "flag")["sun_x_cakes"]
    assert set(flag.unique()) <= {0, 1}
    expected = ((data["Warengruppe"] == CAKES) & (data["Bewoelkung"] <= SUNNY_MAX_OCTAS)).astype(int)
    assert (flag.values == expected.values).all()
    assert flag.sum() > 0


def test_halves_add_up_to_flag(data):
    """Features: Sep-Feb + Mar-Aug = the flag; each column is 0 outside its own months."""
    flag = design_matrix_sun(data, "flag")["sun_x_cakes"]
    halves = design_matrix_sun(data, "halves")[HALF_COLS]
    assert (halves.sum(axis=1).values == flag.values).all()
    in_sep_feb = data["Datum"].dt.month.isin(SEP_FEB).values
    assert (halves.loc[~in_sep_feb, "sun_x_cakes_sep_feb"] == 0).all()
    assert (halves.loc[in_sep_feb, "sun_x_cakes_mar_aug"] == 0).all()
    assert (halves > 0).any().all()


@pytest.mark.parametrize("day", list(HAND_DAYS))
def test_hand_checked_days(data, day):
    """Features: hand-checked cake days from the raw weather file, including two filled days."""
    sunny, column = HAND_DAYS[day]
    rows = data[data["Datum"] == pd.Timestamp(day)]
    cake = rows.index[rows["Warengruppe"] == CAKES]
    assert len(cake) == 1
    assert design_matrix_sun(data, "flag").loc[cake[0], "sun_x_cakes"] == sunny
    halves = design_matrix_sun(data, "halves").loc[cake[0], HALF_COLS]
    assert halves.to_dict() == {c: int(c == column) for c in HALF_COLS}
    other = rows.index[rows["Warengruppe"] != CAKES]
    assert (design_matrix_sun(data, "flag").loc[other, "sun_x_cakes"] == 0).all()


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
    again = predict_sun(model, val.assign(Umsatz=val["Umsatz"] * 10))
    assert (again["prediction"].values == val_pred["prediction"].values).all()


def test_other_groups_same_as_card2(val_pred, card2_pred):
    """All groups except cakes: the same forecasts as card 2 without trend (to rounding)."""
    keep = val_pred["Warengruppe"].isin(OTHER_GROUPS).values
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


def test_kaggle_ids_equal_template(data, template, version):
    """Check C: same ids as Kaggle's test.csv (same set, count, no duplicates), no missing values, all > 0."""
    from sun_model import kaggle_predictions_sun

    sub = kaggle_predictions_sun(data, template, version)
    assert list(sub.columns) == ["id", "umsatz"]
    assert len(sub) == len(template) == N_KAGGLE_ROWS
    assert sub["id"].is_unique
    assert set(sub["id"]) == set(template["id"])
    assert sub["umsatz"].notna().all()
    assert (sub["umsatz"] > 0).all()
