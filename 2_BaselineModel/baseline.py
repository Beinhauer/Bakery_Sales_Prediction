"""Baseline for experiment card 1: average sales per product group x weekday x month (no lags).

Used by card01-baseline.ipynb and tested by checks/test_baseline.py (checks 8, 9, 10, C, D, E, F).

The baseline is lag-free: a forecast depends only on the product group and the date, so it can be
computed for any horizon, including the whole Kaggle year (team decision 2026-12-02, replaces "same
weekday last week"). The averages are learned on training data only when evaluating on the validation
year; for the Kaggle file they are learned on training + validation (all sales known before Aug 2018).

MAPE = 100% / n * sum(|y - y_hat| / y), the course and Kaggle metric (canvas block 4).
"""

from pathlib import Path

import pandas as pd

from holiday_feature import add_holiday_feature

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
GROUPS = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}
KEYS = ["Warengruppe", "weekday", "month"]
VAL_START, VAL_END = pd.Timestamp("2017-08-01"), pd.Timestamp("2018-07-31")

# Kaggle's test.csv, kept outside the repository (team decision 2026-12-02): ids are YYMMDD + group.
KAGGLE_TEMPLATE = Path(__file__).resolve().parents[2] / "test.csv"


def _add_keys(df):
    out = df.copy()
    out["weekday"] = pd.Categorical(out["Datum"].dt.day_name(), categories=WEEKDAYS, ordered=True)
    out["month"] = out["Datum"].dt.month
    return out


def fit_baseline(train):
    """Return the average `Umsatz` per (product group, weekday, month) of the given rows."""
    return _add_keys(train).groupby(KEYS, observed=True)["Umsatz"].mean().rename("prediction")


def predict_baseline(model, rows):
    """Return `rows` with the columns `weekday`, `month` and `prediction` (rows keep their order).

    Raises an error if a row's (group, weekday, month) has no average, instead of leaving a gap.
    """
    out = _add_keys(rows)
    out = out.join(model, on=KEYS)
    if out["prediction"].isna().any():
        missing = out.loc[out["prediction"].isna(), KEYS].drop_duplicates()
        raise ValueError(f"No average for {len(missing)} (group, weekday, month) cells:\n{missing}")
    return out


def _ape(df):
    return 100 * (df["Umsatz"] - df["prediction"]).abs() / df["Umsatz"]


def mape_by(pred, column):
    """MAPE (%) per value of `column` (e.g. `Warengruppe` or `weekday`), weekdays Monday to Sunday."""
    return pred.assign(ape=_ape(pred)).groupby(column, observed=True)["ape"].mean().rename("MAPE")


def _segments(pred):
    """Boolean masks of the segments reported separately (analysis plan, canvas block 4)."""
    hol = add_holiday_feature(pred[["Datum", "Warengruppe"]])["holiday_cat"].astype(str).values
    day, month = pred["Datum"].dt.day, pred["Datum"].dt.month
    return {
        "All rows": pd.Series(True, index=pred.index),
        "Saturdays and Sundays": pred["weekday"].isin(["Saturday", "Sunday"]),
        "Days around public holidays": pd.Series(hol != "normal", index=pred.index),
        "Kiel Week": pred["KielerWoche"] == 1,
        "Christmas (24.-31.12.)": (month == 12) & (day >= 24),
        "Seasonal-bread season (group 6)": pred["Warengruppe"] == 6,
    }


def validation_metrics(pred):
    """Return (MAPE per product group, MAPE per segment), on validation-year rows only (check F)."""
    outside = (pred["Datum"] < VAL_START) | (pred["Datum"] > VAL_END)
    if outside.any():
        raise ValueError(f"{outside.sum()} rows lie outside the validation year: metrics only on validation data")
    by_group = mape_by(pred, "Warengruppe").rename(index=GROUPS).to_frame()
    by_group["rows"] = pred.groupby("Warengruppe")["Umsatz"].size().rename(index=GROUPS)
    ape = _ape(pred)
    segments = pd.DataFrame(
        [{"segment": name, "rows": int(mask.sum()), "MAPE": ape[mask].mean()} for name, mask in _segments(pred).items()]
    ).set_index("segment")
    return by_group, segments


def last_week_reference(data, rows):
    """Reference only: the old stand-in baseline "same weekday last week" for `rows`.

    Returns `rows` with `prediction` = the same product group's turnover 7 days earlier, looked up in
    `data` (sales known at planning time). Rows without a value 7 days earlier (no-sale day, group not
    on offer) get no prediction and are left out of its MAPE.
    """
    last_week = data.set_index(["Datum", "Warengruppe"])["Umsatz"].rename("prediction")
    out = _add_keys(rows)
    out["prediction"] = last_week.reindex(
        pd.MultiIndex.from_arrays([out["Datum"] - pd.Timedelta(days=7), out["Warengruppe"]])
    ).values
    return out


def kaggle_predictions(known, template):
    """Return the Kaggle file (`id,umsatz`) for the rows of `template`, averages from all `known` sales."""
    rows = template.assign(Datum=pd.to_datetime(template["Datum"]))
    pred = predict_baseline(fit_baseline(known), rows)
    return pd.DataFrame({"id": pred["id"], "umsatz": pred["prediction"]})
