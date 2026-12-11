"""Experiment card 8 (Britta): card 2 without trend + sunny days x cakes.

Card: issues/018-card08-sun-cakes-britta.md. Tested by checks/test_card08_britta.py.

The model is the card-2 linear regression without trend (weekday x group + month x group, 99 inputs;
decision 2026-12-08) plus one of two versions of the sunny-day input for cakes (decision 2026-12-11):
- "flag":   sun_x_cakes = 1 on cake rows on a sunny day, else 0
- "halves": the same flag split into sun_x_cakes_sep_feb (autumn + winter) and sun_x_cakes_mar_aug
            (spring + summer); Britta's week-4 analysis found the effect mainly in autumn and winter

Sunny day = cloud cover `Bewoelkung` <= 2 octas (glossary), observed weather with gaps already filled in
prepare_data.build_dataset (observed weather is allowed at planning time, canvas block 6).
Britta's 2_BaselineModel/linear_model.py is reused, not edited. No sales are used as inputs.
"""

import sys
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT = Path(__file__).resolve().parents[1]
for folder in ("0_DataPreparation", "2_BaselineModel"):
    if str(ROOT / folder) not in sys.path:
        sys.path.insert(0, str(ROOT / folder))

from baseline import _add_keys  # noqa: E402
from linear_model import design_matrix  # noqa: E402

VERSIONS = ("flag", "halves")
CAKES = 5
SUNNY_MAX_OCTAS = 2  # glossary: sunny day = Bewoelkung <= 2
SEP_FEB = [9, 10, 11, 12, 1, 2]  # autumn + winter (meteorological seasons)


def sun_columns(rows, version):
    """Return only the sunny-day input columns of `version` for `rows` (same index as `rows`)."""
    if rows["Bewoelkung"].isna().any():
        raise ValueError("Bewoelkung has missing values: fill the weather gaps first (add_filled_weather)")
    flag = ((rows["Warengruppe"] == CAKES) & (rows["Bewoelkung"] <= SUNNY_MAX_OCTAS)).astype(int)
    if version == "flag":
        return pd.DataFrame({"sun_x_cakes": flag}, index=rows.index)
    if version == "halves":
        sep_feb = rows["Datum"].dt.month.isin(SEP_FEB)
        return pd.DataFrame(
            {"sun_x_cakes_sep_feb": flag * sep_feb, "sun_x_cakes_mar_aug": flag * ~sep_feb}, index=rows.index
        ).astype(int)
    raise ValueError(f"Unknown version {version!r}; use one of {VERSIONS}")


def design_matrix_sun(rows, version):
    """Return the 99 card-2 inputs (no trend) followed by the sunny-day columns of `version`."""
    return pd.concat([design_matrix(rows, trend=False), sun_columns(rows, version)], axis=1)


def fit_sun(train, version):
    """Return a linear regression of `Umsatz` on card-2 inputs + sunny days x cakes (least squares, intercept)."""
    model = LinearRegression().fit(design_matrix_sun(train, version), train["Umsatz"])
    model.version_ = version
    return model


def predict_sun(model, rows):
    """Return `rows` with `weekday`, `month` and `prediction` (rows keep their order); never reads `Umsatz`."""
    out = _add_keys(rows)
    X = design_matrix_sun(rows, model.version_)[list(model.feature_names_in_)]
    out["prediction"] = model.predict(X)
    return out


def kaggle_predictions_sun(known, template, version):
    """Return the Kaggle file (`id,umsatz`) for the rows of `template`, model fitted on all `known` sales.

    The Kaggle days get the observed daily weather, gaps filled as in prepare_data (decision 2026-11-18).
    """
    from prepare_data import load_raw
    from temperature_feature import add_filled_weather

    _, weather, _ = load_raw()
    rows = add_filled_weather(template.assign(Datum=pd.to_datetime(template["Datum"])), weather)
    pred = predict_sun(fit_sun(known, version), rows)
    return pd.DataFrame({"id": pred["id"], "umsatz": pred["prediction"]})
