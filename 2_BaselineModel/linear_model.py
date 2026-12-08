"""Linear regression for experiment card 2: weekday x group + month x group (+ a shared time trend).

Used by card02-linear-regression.ipynb and tested by checks/test_card02.py (inputs, checks 8, C, D, E).

The input sets are added together (decision 2026-12-08): the forecast for a row is
intercept + its (group, weekday) effect + its (group, month) effect [+ slope * years since 01.07.2013].
All inputs come from the date and the product group only (no lags), so the model works for any
horizon, including the whole Kaggle year. It is fitted on training data only when evaluating on the
validation year; for the Kaggle file on training + validation.

Card 2 with the trend was not adopted: the shared trend pushed the small, flat groups far too low
(experiments/LOG.md, 2026-12-08). The version without the trend (`trend=False`) is the comparison
model for cards 3-9 (team decision 2026-12-08).
"""

import pandas as pd
from sklearn.linear_model import LinearRegression

from baseline import _add_keys
from group_month import add_group_month, add_time_trend, one_hot_group_month
from group_weekday import add_group_weekday, one_hot_group_weekday


def design_matrix(rows, trend=True):
    """Return the input columns for `rows` in a fixed order: 41 `gw_*`, 58 `gm_*` and, if `trend`, `trend`."""
    parts = [
        one_hot_group_weekday(add_group_weekday(rows), drop_reference=True),
        one_hot_group_month(add_group_month(rows), drop_reference=True),
    ]
    if trend:
        parts.append(add_time_trend(rows)[["trend"]])
    return pd.concat(parts, axis=1)


def fit_linear(train, trend=True):
    """Return a linear regression of `Umsatz` on the inputs of the given rows (with or without the trend)."""
    return LinearRegression().fit(design_matrix(train, trend=trend), train["Umsatz"])


def predict_linear(model, rows):
    """Return `rows` with the columns `weekday`, `month` and `prediction` (rows keep their order).

    Uses exactly the input columns the model was fitted on.
    """
    out = _add_keys(rows)
    X = design_matrix(rows)[list(model.feature_names_in_)]
    out["prediction"] = model.predict(X)
    return out


def kaggle_predictions_linear(known, template, trend=True):
    """Return the Kaggle file (`id,umsatz`) for the rows of `template`, model fitted on all `known` sales."""
    rows = template.assign(Datum=pd.to_datetime(template["Datum"]))
    pred = predict_linear(fit_linear(known, trend=trend), rows)
    return pd.DataFrame({"id": pred["id"], "umsatz": pred["prediction"]})
