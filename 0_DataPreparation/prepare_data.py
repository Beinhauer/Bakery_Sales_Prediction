"""Data pipeline: load, join and clean the bakery data, then split it by time (experiment card 1).

Used by 2_BaselineModel/card01-baseline.ipynb and tested by checks/test_baseline.py (checks 5 and 7).

Data decisions (DECISIONS.md, 2026-11-18 and 2026-12-01):
- Left join of weather and Kiel Week onto sales by date; a date missing from the Kiel Week file is 0.
- Missing sales rows mean "not on offer": they are not added as 0.
- 2014-05-05 is removed (probably 3 days booked together).
- Weather gaps are filled by linear interpolation (temperature_feature.fill_weather_gaps).
- Split by time: training up to 31.07.2017, validation 01.08.2017 - 31.07.2018. The Kaggle year
  (01.08.2018 - 31.07.2019) has no sales in these files.

Not here yet: the precipitation flag from `Wettercode` (moved to card 9: which codes count as
precipitation is still to be decided).
"""

import pandas as pd

from temperature_feature import add_filled_weather

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
REMOVED_DAYS = ["2014-05-05"]
TRAIN_END = pd.Timestamp("2017-07-31")
VAL_END = pd.Timestamp("2018-07-31")


def load_raw():
    """Return the raw sales, weather and Kiel Week tables (read-only course files)."""
    sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    weather = pd.read_csv(BASE_URL + "wetter.csv", parse_dates=["Datum"])
    kiwo = pd.read_csv(BASE_URL + "kiwo.csv", parse_dates=["Datum"])
    return sales, weather, kiwo


def build_dataset():
    """Return one row per (date, product group) with sales, filled weather and the Kiel Week flag."""
    sales, weather, kiwo = load_raw()
    df = sales.merge(weather, on="Datum", how="left").merge(kiwo, on="Datum", how="left")
    if len(df) != len(sales):
        raise ValueError(f"The join changed the row count: {len(sales)} -> {len(df)}")
    df["KielerWoche"] = df["KielerWoche"].fillna(0).astype(int)
    df = df[~df["Datum"].isin(pd.to_datetime(REMOVED_DAYS))]
    df = add_filled_weather(df, weather)
    return df.sort_values(["Datum", "Warengruppe"]).reset_index(drop=True)


def split_by_time(df):
    """Return (training, validation): training up to 31.07.2017, validation 01.08.2017 - 31.07.2018."""
    train = df[df["Datum"] <= TRAIN_END].reset_index(drop=True)
    val = df[(df["Datum"] > TRAIN_END) & (df["Datum"] <= VAL_END)].reset_index(drop=True)
    return train, val
