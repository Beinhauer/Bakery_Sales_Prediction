"""Experiment card 7 (Mercy): card 2 without trend + temperature x product group.

Card: issues/017-card07-temperature-mercy.md. Tested by checks/test_card07_mercy.py.

The model is the card-2 linear regression without trend (weekday x group + month x group, 99 inputs;
decision 2026-12-08) plus one of two versions of Mercy's week-4 temperature feature
(0_DataPreparation/temperature_feature.py, decision 2026-12-01):
- "line":  temp_x_croissants, temp_x_confectionery (the day's temperature on rows of that group, else 0)
- "bands": 6 columns tb_<group>_<band> for mild / warm / hot (reference band `cold` dropped)

Britta's 2_BaselineModel/linear_model.py is reused, not edited. Temperature is the observed daily mean with
gaps already filled in prepare_data.build_dataset (observed weather is allowed at planning time, canvas block 6).
No sales are used as inputs, so the model works for any horizon.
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
from temperature_feature import NEW_COLS, add_temp_bands, add_temp_group_interactions, band_columns  # noqa: E402

VERSIONS = ("line", "bands")


def temperature_columns(rows, version):
    """Return only the temperature input columns of `version` for `rows` (same index as `rows`)."""
    if version == "line":
        return add_temp_group_interactions(rows)[NEW_COLS]
    if version == "bands":
        return add_temp_bands(rows)[band_columns(drop_reference=True)]
    raise ValueError(f"Unknown version {version!r}; use one of {VERSIONS}")


def design_matrix_temp(rows, version):
    """Return the 99 card-2 inputs (no trend) followed by the temperature columns of `version`."""
    return pd.concat([design_matrix(rows, trend=False), temperature_columns(rows, version)], axis=1)


def fit_temp(train, version):
    """Return a linear regression of `Umsatz` on card-2 inputs + temperature (ordinary least squares, intercept)."""
    model = LinearRegression().fit(design_matrix_temp(train, version), train["Umsatz"])
    model.version_ = version
    return model


def predict_temp(model, rows):
    """Return `rows` with `weekday`, `month` and `prediction` (rows keep their order); never reads `Umsatz`."""
    out = _add_keys(rows)
    X = design_matrix_temp(rows, model.version_)[list(model.feature_names_in_)]
    out["prediction"] = model.predict(X)
    return out


def kaggle_predictions_temp(known, template, version):
    """Return the Kaggle file (`id,umsatz`) for the rows of `template`, model fitted on all `known` sales.

    The Kaggle days get the observed daily weather, gaps filled as in prepare_data (decision 2026-11-18).
    """
    from prepare_data import load_raw
    from temperature_feature import add_filled_weather

    _, weather, _ = load_raw()
    rows = add_filled_weather(template.assign(Datum=pd.to_datetime(template["Datum"])), weather)
    pred = predict_temp(fit_temp(known, version), rows)
    return pd.DataFrame({"id": pred["id"], "umsatz": pred["prediction"]})
