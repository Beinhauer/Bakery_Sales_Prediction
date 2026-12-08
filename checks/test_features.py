"""Feature checks (analysis plan, canvas block 8).

- Checks A and 8 for the feature weekday x product group (0_DataPreparation/group_weekday.py).
- Check G and 8 for the holiday feature and its interaction with the product group
  (0_DataPreparation/holiday_feature.py).
- Checks 6, H and 8 for filling the weather gaps, the feature temperature x product group and the
  temperature bands x product group (0_DataPreparation/temperature_feature.py).
- Card 2 and check 8 for month x product group and the time trend (0_DataPreparation/group_month.py).

The checks import the same code the notebooks run. Expected categories and hand-checked dates are
written out here, independently of that code.
Run all checks with: uv run pytest checks
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "0_DataPreparation"))
from group_month import add_group_month, add_time_trend, one_hot_group_month  # noqa: E402
from group_weekday import add_group_weekday, one_hot_group_weekday  # noqa: E402
from holiday_feature import add_holiday_feature, one_hot_group_holiday, one_hot_holiday  # noqa: E402
from temperature_feature import add_filled_weather, add_temp_bands, add_temp_group_interactions, band_columns  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
TRAIN_END = "2017-07-31"  # decision log, split

# Independent source of truth: product groups 1-6 (dataset documentation) x weekdays Monday-Sunday.
EXPECTED_WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
EXPECTED_COMBOS = [f"{g}_{w}" for g in range(1, 7) for w in EXPECTED_WEEKDAYS]


@pytest.fixture(scope="module")
def sales():
    raw = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    return raw[raw["Datum"] != "2014-05-05"].reset_index(drop=True)


@pytest.fixture(scope="module")
def features(sales):
    return add_group_weekday(sales)


def test_fixed_42_categories_monday_to_sunday(features):
    """Check A: exactly the 42 fixed categories, weekdays ordered Monday-Sunday, none missing."""
    assert list(features["weekday"].cat.categories) == EXPECTED_WEEKDAYS
    assert list(features["group_weekday"].cat.categories) == EXPECTED_COMBOS
    assert features["group_weekday"].notna().all()


def test_category_matches_date_and_group(features):
    """Check A: each row's category is its own product group and the weekday of its date."""
    expected = features["Warengruppe"].astype(str) + "_" + features["Datum"].dt.day_name()
    assert (features["group_weekday"].astype(str) == expected).all()


def test_one_hot_exactly_one_per_row(features):
    """Check A: 42 columns in fixed order, exactly one 1 per row; 41 without the reference."""
    full = one_hot_group_weekday(features)
    assert list(full.columns) == [f"gw_{c}" for c in EXPECTED_COMBOS]
    assert (full.sum(axis=1) == 1).all()
    reduced = one_hot_group_weekday(features, drop_reference=True)
    assert reduced.shape[1] == 41 and "gw_1_Monday" not in reduced.columns


def test_every_combination_in_training(features):
    """Check A: every combination occurs in the training period (Jul 2013 - Jul 2017)."""
    train = features[features["Datum"] <= TRAIN_END]
    assert set(EXPECTED_COMBOS) <= set(train["group_weekday"].astype(str))


@pytest.mark.parametrize("planning_sunday", ["2014-03-02", "2016-11-27", "2017-12-31"])
def test_later_sales_change_no_input(sales, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no input of the coming week."""
    changed = sales.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    before = one_hot_group_weekday(add_group_weekday(sales))[week]
    after = one_hot_group_weekday(add_group_weekday(changed))[week]
    assert week.sum() > 0
    pd.testing.assert_frame_equal(before, after)


# ---------------------------------------------------------------------------------------------
# Holiday feature (check G and check 8). Decision draft 2026-12-01, pending team confirmation.
# ---------------------------------------------------------------------------------------------

EXPECTED_HOL_CATS = ["normal", "day_before_closed", "holiday_open", "day_after"]
EXPECTED_HG_COMBOS = [f"{g}_{c}" for g in range(1, 7) for c in EXPECTED_HOL_CATS]

# Hand-checked against the official calendar of Schleswig-Holstein (independent of the code).
HAND_CHECKED = {
    "2017-04-13": "day_before_closed",  # Thursday before Good Friday
    "2017-04-14": "holiday_open",       # Good Friday (shop closed, so no rows; the date alone says holiday)
    "2017-04-15": "day_after",          # Saturday after Good Friday
    "2017-04-17": "holiday_open",       # Easter Monday, shop open
    "2017-05-25": "holiday_open",       # Ascension Day, shop open
    "2017-10-30": "day_before_closed",  # before Reformation Day 2017 (one-off)
    "2017-11-01": "day_after",          # after Reformation Day 2017
    "2017-12-24": "day_before_closed",  # Christmas Eve, before 25.12.
    "2017-12-27": "day_after",          # after 26.12.
    "2017-12-31": "normal",             # New Year's Eve has its own input, so not day_before_closed
    "2018-01-02": "day_after",          # after New Year
    "2018-05-20": "normal",             # before Whit Monday: shop is normally open on Whit Monday
    "2018-10-30": "day_before_closed",  # Kaggle year: Reformation Day permanent from 2018
    "2016-06-15": "normal",             # an ordinary Wednesday
}


@pytest.fixture(scope="module")
def hol_features(sales):
    return add_holiday_feature(sales)


def test_holiday_fixed_categories(hol_features):
    """Check G: exactly the 4 fixed categories in fixed order, and 24 fixed interaction categories."""
    assert list(hol_features["holiday_cat"].cat.categories) == EXPECTED_HOL_CATS
    assert list(hol_features["group_holiday"].cat.categories) == EXPECTED_HG_COMBOS
    assert hol_features["holiday_cat"].notna().all()
    assert hol_features["group_holiday"].notna().all()


def test_holiday_one_hot_exactly_one_per_row(hol_features):
    """Check G: 4 columns, exactly one 1 per row; 3 without the reference hol_normal."""
    full = one_hot_holiday(hol_features)
    assert list(full.columns) == [f"hol_{c}" for c in EXPECTED_HOL_CATS]
    assert (full.sum(axis=1) == 1).all()
    reduced = one_hot_holiday(hol_features, drop_reference=True)
    assert list(reduced.columns) == [f"hol_{c}" for c in EXPECTED_HOL_CATS[1:]]


def test_group_holiday_one_hot_exactly_one_per_row(hol_features):
    """Check G: 24 interaction columns in fixed order, one 1 per row, matching the row's group and category."""
    full = one_hot_group_holiday(hol_features)
    assert list(full.columns) == [f"hg_{c}" for c in EXPECTED_HG_COMBOS]
    assert (full.sum(axis=1) == 1).all()
    expected = "hg_" + hol_features["Warengruppe"].astype(str) + "_" + hol_features["holiday_cat"].astype(str)
    assert (full.idxmax(axis=1) == expected).all()
    special = one_hot_group_holiday(hol_features, drop_normal=True)
    assert special.shape[1] == 18 and not any(c.endswith("_normal") for c in special.columns)


def test_holiday_hand_checked_dates():
    """Check G: known dates get the expected category (also dates without sales rows and the Kaggle year)."""
    dates = pd.DataFrame({"Datum": pd.to_datetime(list(HAND_CHECKED)), "Warengruppe": 1})
    got = add_holiday_feature(dates)["holiday_cat"].astype(str).tolist()
    assert got == list(HAND_CHECKED.values())


@pytest.mark.parametrize("planning_sunday", ["2016-04-24", "2017-04-09", "2017-12-17"])  # weeks with 1 May, Easter, Christmas
def test_holiday_later_sales_change_no_input(sales, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no holiday input of the coming week."""
    changed = sales.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    assert week.sum() > 0
    for encode in (one_hot_holiday, one_hot_group_holiday):
        before = encode(add_holiday_feature(sales))[week]
        after = encode(add_holiday_feature(changed))[week]
        pd.testing.assert_frame_equal(before, after)


@pytest.mark.parametrize("planning_sunday", ["2016-04-24", "2017-04-09", "2017-12-17"])  # weeks with 1 May, Easter, Christmas
def test_holiday_needs_no_other_rows(sales, planning_sunday):
    """Check 8: the inputs of the coming week are the same when every other sales row is deleted.

    This catches a feature that reads "closed" from missing sales rows: whether the shop opens on
    a later day is then taken from the future, not from the calendar.
    """
    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    only_week = sales[week]
    for encode in (one_hot_holiday, one_hot_group_holiday):
        full = encode(add_holiday_feature(sales))[week]
        alone = encode(add_holiday_feature(only_week))
        pd.testing.assert_frame_equal(full, alone)


# ---------------------------------------------------------------------------------------------
# Weather gaps (check 6) and temperature x product group (checks H and 8).
# Decision log 2026-11-18 ("Weather gaps and weather code"); feature by Mercy, decision pending.
# ---------------------------------------------------------------------------------------------

WEATHER = ["Temperatur", "Windgeschwindigkeit", "Bewoelkung"]

# Hand-calculated from the raw weather file (independent of the code): a straight line between the
# last known day before the gap and the first known day after it.
#   11.12.2016: no weather row; 10.12. = 9.5 °C, wind 10, cloud 7; 12.12. = 4.875 °C, wind 4, cloud 7
#   04./05.10.2017: no weather row; 03.10. = 14.2625 °C, wind 14, cloud 5; 06.10. = 13.8875 °C, wind 13, cloud 1
#   30.10.-08.11.2017: cloud cover missing; 29.10. = 2 octas, 09.11. = 6 octas (11 days apart)
HAND_FILLED = {
    ("2016-12-11", "Temperatur"): (9.5 + 4.875) / 2,                  # 7.1875
    ("2016-12-11", "Windgeschwindigkeit"): (10 + 4) / 2,              # 7.0
    ("2016-12-11", "Bewoelkung"): 7,
    ("2017-10-04", "Temperatur"): 14.2625 + (13.8875 - 14.2625) / 3,  # 14.1375
    ("2017-10-05", "Temperatur"): 14.2625 + 2 * (13.8875 - 14.2625) / 3,  # 14.0125
    ("2017-10-04", "Bewoelkung"): 4,   # 5 - 4/3 = 3.67, rounded
    ("2017-10-05", "Bewoelkung"): 2,   # 5 - 8/3 = 2.33, rounded
    ("2017-10-30", "Bewoelkung"): 2,   # 2 + 4/11 = 2.36, rounded
    ("2017-11-08", "Bewoelkung"): 6,   # 2 + 40/11 = 5.64, rounded
}

# Hand-checked from the raw weather file: 03.07.2017 = 18.625 °C
HAND_CHECKED_TEMP = {"2017-07-03": 18.625}
EXPECTED_TEMP_COLS = {3: "temp_x_croissants", 4: "temp_x_confectionery"}  # glossary: 3 Croissants, 4 Confectionery


@pytest.fixture(scope="module")
def weather():
    return pd.read_csv(BASE_URL + "wetter.csv", parse_dates=["Datum"])


@pytest.fixture(scope="module")
def merged(sales, weather):
    """Sales with that day's raw weather (left join, decision log 2026-11-18), before filling."""
    return sales.merge(weather[["Datum"] + WEATHER], on="Datum", how="left")


@pytest.fixture(scope="module")
def filled(merged, weather):
    return add_filled_weather(merged, weather)


@pytest.fixture(scope="module")
def temp_features(filled):
    return add_temp_group_interactions(filled)


def test_weather_filled_on_every_sales_day(merged, filled):
    """Check 6: no missing temperature, cloud cover or wind on any sales day after filling; rows unchanged."""
    assert merged[WEATHER].isna().any(axis=1).sum() > 0  # there were gaps to fill
    assert len(filled) == len(merged) == 9329
    assert filled[WEATHER].notna().all().all()
    assert filled["Bewoelkung"].between(0, 8).all()
    assert (filled["Bewoelkung"] == filled["Bewoelkung"].round()).all()  # whole octas


def test_weather_existing_values_unchanged(merged, filled):
    """Check 6: every value that was in the weather file stays exactly as it was."""
    for col in WEATHER:
        had_value = merged[col].notna()
        pd.testing.assert_series_equal(filled.loc[had_value, col], merged.loc[had_value, col])


@pytest.mark.parametrize("key", list(HAND_FILLED))
def test_weather_hand_calculated_gaps(filled, key):
    """Check 6: filled gaps equal the hand-calculated straight line between the neighbouring days."""
    date, col = key
    got = filled.loc[filled["Datum"] == date, col]
    assert len(got) > 0
    assert got.round(6).eq(round(HAND_FILLED[key], 6)).all()


def test_temp_interaction_columns(temp_features):
    """Check H: each column equals the temperature on its own group's rows and 0 on all other rows."""
    assert len(temp_features) == 9329
    for group, col in EXPECTED_TEMP_COLS.items():
        assert col in temp_features.columns
        assert temp_features[col].notna().all()
        own = temp_features["Warengruppe"] == group
        assert own.sum() > 0
        assert (temp_features.loc[own, col] == temp_features.loc[own, "Temperatur"]).all()
        assert (temp_features.loc[~own, col] == 0).all()


def test_temp_hand_checked_value(temp_features):
    """Check H: on a hand-checked day, only the croissant and confectionery rows carry the temperature."""
    for date, temp in HAND_CHECKED_TEMP.items():
        day = temp_features[temp_features["Datum"] == date].set_index("Warengruppe")
        assert day.loc[3, "temp_x_croissants"] == temp and day.loc[3, "temp_x_confectionery"] == 0
        assert day.loc[4, "temp_x_confectionery"] == temp and day.loc[4, "temp_x_croissants"] == 0
        others = day.drop(index=[3, 4])
        assert (others[list(EXPECTED_TEMP_COLS.values())] == 0).all().all()


def test_temp_interaction_needs_filled_temperature(merged):
    """Check H: building the feature on unfilled temperature stops with an error instead of leaving gaps."""
    with pytest.raises(ValueError):
        add_temp_group_interactions(merged)


@pytest.mark.parametrize("planning_sunday", ["2014-07-06", "2016-12-04", "2017-10-01"])  # summer, a weather gap, a weather gap
def test_temp_later_sales_change_no_input(filled, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no temperature input of the coming week."""
    changed = filled.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (filled["Datum"] > planning_sunday) & (filled["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    assert week.sum() > 0
    cols = list(EXPECTED_TEMP_COLS.values())
    before = add_temp_group_interactions(filled)[week][cols]
    after = add_temp_group_interactions(changed)[week][cols]
    pd.testing.assert_frame_equal(before, after)


# Temperature bands x product group (check H). Boundaries 8 / 15 / 22 °C chosen by Mercy; decision pending.
EXPECTED_BANDS = ["cold", "mild", "warm", "hot"]
EXPECTED_BAND_COLS = [f"tb_{g}_{b}" for g in ["croissants", "confectionery"] for b in EXPECTED_BANDS]

# Hand-checked boundaries: a value exactly on a boundary belongs to the warmer band
HAND_CHECKED_BANDS = {-8.5: "cold", 7.99: "cold", 8.0: "mild", 14.99: "mild", 15.0: "warm",
                      21.99: "warm", 22.0: "hot", 31.4: "hot"}


def expected_band(temp):
    """Band written out with plain comparisons, independently of the feature code."""
    if temp < 8:
        return "cold"
    if temp < 15:
        return "mild"
    if temp < 22:
        return "warm"
    return "hot"


@pytest.fixture(scope="module")
def band_features(filled):
    return add_temp_bands(filled)


def test_band_hand_checked_boundaries():
    """Check H: values on and next to the boundaries get the expected band."""
    rows = pd.DataFrame({"Temperatur": list(HAND_CHECKED_BANDS), "Warengruppe": 3})
    got = add_temp_bands(rows)["temp_band"].astype(str).tolist()
    assert got == list(HAND_CHECKED_BANDS.values())


def test_band_fixed_categories_and_columns(band_features):
    """Check H: 4 fixed bands in order cold < mild < warm < hot; 8 fixed columns; 6 without the reference."""
    assert list(band_features["temp_band"].cat.categories) == EXPECTED_BANDS
    assert band_features["temp_band"].cat.ordered
    assert band_features["temp_band"].notna().all()
    assert band_columns() == EXPECTED_BAND_COLS
    reduced = band_columns(drop_reference=True)
    assert len(reduced) == 6 and not any(c.endswith("_cold") for c in reduced)


def test_band_matches_temperature(band_features):
    """Check H: every row's band equals the band written out by hand from its temperature."""
    expected = band_features["Temperatur"].map(expected_band)
    assert (band_features["temp_band"].astype(str) == expected).all()


def test_band_one_hot_per_row(band_features):
    """Check H: focus-group rows have exactly one 1 in their own 4 columns; all other rows are 0."""
    cols = {"croissants": EXPECTED_BAND_COLS[:4], "confectionery": EXPECTED_BAND_COLS[4:]}
    for group, name, other in [(3, "croissants", "confectionery"), (4, "confectionery", "croissants")]:
        rows = band_features[band_features["Warengruppe"] == group]
        assert (rows[cols[name]].sum(axis=1) == 1).all()
        assert (rows[cols[other]] == 0).all().all()
        hit = rows[cols[name]].idxmax(axis=1).str.replace(f"tb_{name}_", "", regex=False)
        assert (hit == rows["temp_band"].astype(str)).all()
    others = band_features[~band_features["Warengruppe"].isin([3, 4])]
    assert (others[EXPECTED_BAND_COLS] == 0).all().all()


def test_band_needs_filled_temperature(merged):
    """Check H: building bands on unfilled temperature stops with an error instead of leaving gaps."""
    with pytest.raises(ValueError):
        add_temp_bands(merged)


@pytest.mark.parametrize("planning_sunday", ["2014-07-06", "2016-12-04", "2017-10-01"])
def test_band_later_sales_change_no_input(filled, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no band input of the coming week."""
    changed = filled.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (filled["Datum"] > planning_sunday) & (filled["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    assert week.sum() > 0
    before = add_temp_bands(filled)[week][EXPECTED_BAND_COLS]
    after = add_temp_bands(changed)[week][EXPECTED_BAND_COLS]
    pd.testing.assert_frame_equal(before, after)


# ---------------------------------------------------------------------------------------------
# Month x product group and the time trend (card 2; decision 2026-12-08).
# ---------------------------------------------------------------------------------------------

# Independent source of truth: groups 1-5 sold in every month; seasonal bread (6) only Oct-Jan (glossary).
EXPECTED_MONTH_COMBOS = [f"{g}_{m:02d}" for g in range(1, 6) for m in range(1, 13)] + [
    f"6_{m:02d}" for m in (1, 10, 11, 12)
]
EXPECTED_MONTH_REFERENCES = [f"gm_{g}_01" for g in range(1, 7)]  # January in every group

# Hand-calculated: years since 01.07.2013, counted as days / 365.25.
HAND_CHECKED_TREND = {"2013-07-01": 0.0, "2017-07-01": 4.0, "2015-07-01": 730 / 365.25}


@pytest.fixture(scope="module")
def month_features(sales):
    return add_group_month(sales)


def test_month_fixed_64_categories(month_features):
    """Card 2: exactly the 64 fixed (group, month) categories, months January-December, none missing."""
    assert sorted(month_features["group_month"].cat.categories) == sorted(EXPECTED_MONTH_COMBOS)
    assert len(month_features["group_month"].cat.categories) == 64
    assert month_features["group_month"].notna().all()


def test_month_category_matches_date_and_group(month_features):
    """Card 2: each row's category is its own product group and the month of its date."""
    expected = month_features["Warengruppe"].astype(str) + "_" + month_features["Datum"].dt.strftime("%m")
    assert (month_features["group_month"].astype(str) == expected).all()


def test_month_one_hot_exactly_one_per_row(month_features):
    """Card 2: 64 columns, exactly one 1 per row; 58 without the January reference of each group."""
    full = one_hot_group_month(month_features)
    assert sorted(full.columns) == sorted(f"gm_{c}" for c in EXPECTED_MONTH_COMBOS)
    assert (full.sum(axis=1) == 1).all()
    reduced = one_hot_group_month(month_features, drop_reference=True)
    assert reduced.shape[1] == 58
    assert not set(EXPECTED_MONTH_REFERENCES) & set(reduced.columns)


def test_month_every_combination_in_training(month_features):
    """Card 2: every (group, month) combination occurs in the training period (Jul 2013 - Jul 2017)."""
    train = month_features[month_features["Datum"] <= TRAIN_END]
    assert set(EXPECTED_MONTH_COMBOS) <= set(train["group_month"].astype(str))


def test_trend_hand_checked_values():
    """Card 2: time trend = years since 01.07.2013, from the date alone."""
    dates = pd.DataFrame({"Datum": pd.to_datetime(list(HAND_CHECKED_TREND))})
    got = add_time_trend(dates)["trend"].tolist()
    assert got == pytest.approx(list(HAND_CHECKED_TREND.values()))


@pytest.mark.parametrize("planning_sunday", ["2014-03-02", "2016-11-27", "2017-12-31"])
def test_month_and_trend_later_sales_change_no_input(sales, planning_sunday):
    """Check 8: changing all sales after the planning Sunday changes no month or trend input."""
    changed = sales.copy()
    later = changed["Datum"] > planning_sunday
    changed.loc[later, "Umsatz"] = changed.loc[later, "Umsatz"] * 10 + 1000

    week = (sales["Datum"] > planning_sunday) & (sales["Datum"] <= pd.Timestamp(planning_sunday) + pd.Timedelta(days=7))
    assert week.sum() > 0
    for frame_before, frame_after in [
        (one_hot_group_month(add_group_month(sales)), one_hot_group_month(add_group_month(changed))),
        (add_time_trend(sales)[["trend"]], add_time_trend(changed)[["trend"]]),
    ]:
        pd.testing.assert_frame_equal(frame_before[week], frame_after[week])
