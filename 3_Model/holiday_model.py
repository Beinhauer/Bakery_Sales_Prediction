"""Experiment card 3 (Phelgon): card 2 without trend + holiday category x product group.

Card: issues/019-card03-holidays-phelgon.md. Tested by checks/test_card03_phelgon.py.

The model is the card-2 linear regression without trend (weekday x group + month x group, 99 inputs;
decision 2026-12-08) plus the 18 holiday x group columns `hg_<group>_<category>` for the special-day
categories day_before_closed, holiday_open and day_after (Phelgon's feature, decision 2026-12-01,
confirmed 2026-12-02). Normal days have all 18 columns at 0.

The categories come from the date only (public holidays of Schleswig-Holstein + a fixed list of holidays
on which the shop closes), so they are known in advance (canvas block 6) and exist for every Kaggle day.
Britta's 2_BaselineModel/linear_model.py and 0_DataPreparation/holiday_feature.py are reused, not edited.
No sales are used as inputs.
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
from holiday_feature import add_holiday_feature, one_hot_group_holiday  # noqa: E402
from linear_model import design_matrix  # noqa: E402


def holiday_columns(rows):
    """Return only the 18 holiday x group columns for `rows` (same index as `rows`)."""
    return one_hot_group_holiday(add_holiday_feature(rows[["Datum", "Warengruppe"]]), drop_normal=True).set_axis(
        rows.index
    )


def design_matrix_hol(rows):
    """Return the 99 card-2 inputs (no trend) followed by the 18 holiday x group columns."""
    return pd.concat([design_matrix(rows, trend=False), holiday_columns(rows)], axis=1)


def fit_hol(train):
    """Return a linear regression of `Umsatz` on card-2 inputs + holidays x group (least squares, intercept)."""
    return LinearRegression().fit(design_matrix_hol(train), train["Umsatz"])


def predict_hol(model, rows):
    """Return `rows` with `weekday`, `month` and `prediction` (rows keep their order); never reads `Umsatz`."""
    out = _add_keys(rows)
    X = design_matrix_hol(rows)[list(model.feature_names_in_)]
    out["prediction"] = model.predict(X)
    return out


def kaggle_predictions_hol(known, template):
    """Return the Kaggle file (`id,umsatz`) for the rows of `template`, model fitted on all `known` sales."""
    rows = template.assign(Datum=pd.to_datetime(template["Datum"]))
    pred = predict_hol(fit_hol(known), rows)
    return pd.DataFrame({"id": pred["id"], "umsatz": pred["prediction"]})
