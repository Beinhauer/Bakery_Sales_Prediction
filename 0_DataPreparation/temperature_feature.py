"""Feature: temperature x product group for croissants and confectionery, plus filling the weather gaps.

Used by mercy-temperature-feature.ipynb and tested by checks/test_features.py (checks 6, H and 8).

Weather gaps (decision log, 2026-11-18, "Weather gaps and weather code"): days without a weather row
and days without cloud cover are filled from the days just before and after the gap, by linear
interpolation in time (the same method as britta-sun.ipynb). Cloud cover is rounded to whole octas.

Interaction variables: one column per focus group. It holds the day's temperature on rows of that
product group and 0 on all other rows, so a model can learn a separate temperature effect for each
group (training period: croissants rise with temperature, confectionery falls slightly).

Temperature bands (data transformation, metric -> categorical): every day gets one of 4 fixed bands,
cold (< 8 °C), mild (8 to < 15), warm (15 to < 22), hot (>= 22). A boundary value belongs to the warmer
band. The boundaries follow where croissant sales change shape in the training period (flat below
about 8 °C, rising up to about 22 °C, levelling off above). Chosen by Mercy. For the two focus groups,
each band is combined with the product group into one-hot columns `tb_<group>_<band>`; the straight-line
variables above are kept, and validation decides which version forecasts better.

The feature uses only the weather of the same day, never sales. Observed weather for the planned days
is allowed at planning time (canvas block 6), so the feature stays inside the leakage boundary.
"""

import pandas as pd

WEATHER_COLS = ["Temperatur", "Windgeschwindigkeit", "Bewoelkung"]

# Focus groups (dataset documentation / glossary): 3 = Croissants, 4 = Confectionery
INTERACTIONS = {3: "temp_x_croissants", 4: "temp_x_confectionery"}
NEW_COLS = list(INTERACTIONS.values())

# Temperature bands: fixed order from cold to hot; lower boundaries of mild, warm, hot in °C
BANDS = ["cold", "mild", "warm", "hot"]
BAND_EDGES = [8, 15, 22]
BAND_GROUPS = {3: "croissants", 4: "confectionery"}
BAND_COLS = [f"tb_{name}_{band}" for name in BAND_GROUPS.values() for band in BANDS]  # 8 fixed columns
REFERENCE_BAND = "cold"  # dropped in models next to a product-group input (avoids repeating it)


def fill_weather_gaps(weather):
    """Return the daily weather (index = every calendar day) with gaps filled by linear interpolation.

    Days without a row in `weather` appear as gaps and are filled too. Cloud cover is rounded to whole octas.
    """
    daily = weather.set_index("Datum")[WEATHER_COLS]
    full_days = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
    filled = daily.reindex(full_days).interpolate(method="time")
    filled["Bewoelkung"] = filled["Bewoelkung"].round()
    filled.index.name = "Datum"
    return filled


def add_filled_weather(df, weather):
    """Return a copy of `df` whose weather columns are replaced by the gap-filled daily weather."""
    filled = fill_weather_gaps(weather)
    out = df.copy()
    for col in WEATHER_COLS:
        out[col] = out["Datum"].map(filled[col])
    return out


def add_temp_group_interactions(df):
    """Return a copy of `df` with `temp_x_croissants` and `temp_x_confectionery`.

    Each column equals `Temperatur` on rows of its product group and 0 on all other rows.
    `Temperatur` must already be filled (see `add_filled_weather`).
    """
    if df["Temperatur"].isna().any():
        raise ValueError("Temperatur has missing values: fill the weather gaps first (add_filled_weather)")
    out = df.copy()
    for group, col in INTERACTIONS.items():
        out[col] = out["Temperatur"].where(out["Warengruppe"] == group, 0.0)
    return out


def temperature_band(temps):
    """Return the temperature band (ordered categorical: cold < mild < warm < hot) for a Series of °C values.

    A value exactly on a boundary belongs to the warmer band (e.g. 8.0 °C is mild).
    """
    if pd.Series(temps).isna().any():
        raise ValueError("Temperatur has missing values: fill the weather gaps first (add_filled_weather)")
    edges = [float("-inf")] + BAND_EDGES + [float("inf")]
    return pd.cut(temps, bins=edges, labels=BANDS, right=False, ordered=True)


def add_temp_bands(df):
    """Return a copy of `df` with `temp_band` and the 8 one-hot columns `tb_<group>_<band>`.

    `tb_croissants_hot` is 1 on croissant rows on hot days and 0 everywhere else; the same for every
    band and for confectionery. On rows of other product groups all 8 columns are 0.
    """
    out = df.copy()
    out["temp_band"] = temperature_band(out["Temperatur"])
    for group, name in BAND_GROUPS.items():
        in_group = out["Warengruppe"] == group
        for band in BANDS:
            out[f"tb_{name}_{band}"] = (in_group & (out["temp_band"] == band)).astype(int)
    return out


def band_columns(drop_reference=False):
    """The 8 band x group column names, or 6 without the reference band `cold`."""
    if drop_reference:
        return [c for c in BAND_COLS if not c.endswith(f"_{REFERENCE_BAND}")]
    return list(BAND_COLS)
