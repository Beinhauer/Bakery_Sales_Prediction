# Card 7 (Mercy): Card 2 + temperature × product group

Labels: experiment, ready-for-agent

Status: closed (2026-12-11), **not adopted** (FAIL under rule R). Result: `experiments/LOG.md` (card 7, Mercy), notebook `3_Model/mercy-temperature.ipynb`. Overall MAPE 22.00% (line) and 21.94% (bands) vs. 22.02% for card 2 without trend; needs ≤ 21.52%. No group more than 1 point worse. Second verdict (success rule, canvas block 4, vs. card 1 in every group): FAIL, lower only in bread and confectionery. Kaggle file (bands, not submitted): `3_Model/submission_card07_mercy_temperature_bands.csv`. Whether temperature is a candidate for card 11 is open for the team.

Owner: Mercy. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Detailed version of [Card 7](008-card07-temperature.md) for the course step "card 2 plus your change"; same number, same comparison model, same rule. Britta's card 008 is left unchanged.

## Hypothesis
Croissants sell more on warmer days and confectionery slightly less, beyond what the month input already captures (decision 2026-12-01). In the training period the correlation with temperature is +0.63 for croissants and −0.12 for confectionery, but within the same month only +0.14 and 0.00, so the extra gain on top of month × group is expected to be small. Croissant sales level off above about 22 °C, so the bands (b) may fit better than the straight line (a).

## Change
One change on top of the **card-2 model without trend** (weekday × group + month × group, 99 inputs; decision 2026-12-08): add Mercy's week-4 temperature feature, reused unchanged from `0_DataPreparation/temperature_feature.py`:

1. `add_filled_weather` – fill weather gaps by linear interpolation (decision 2026-11-18).
2. Two versions, each run separately:
   - **(a) straight line:** `add_temp_group_interactions` → `temp_x_croissants`, `temp_x_confectionery` (99 + 2 = 101 inputs).
   - **(b) bands:** `add_temp_bands` + `band_columns(drop_reference=True)` → 6 columns `tb_<group>_<band>`, reference band `cold` (99 + 6 = 105 inputs).

Same model as card 2: scikit-learn `LinearRegression` (ordinary least squares, with intercept), no randomness. Britta's `2_BaselineModel/linear_model.py` is not edited; the extra columns are added in a new helper (e.g. `3_Model/temperature_model.py`) that calls `design_matrix(rows, trend=False)` and appends the temperature columns.
Notebook: `3_Model/mercy-temperature.ipynb` (course naming `3_Model/<name>-<change>.ipynb`).

## Validation and metric (same as card 2)
- Training 01.07.2013 – 31.07.2017 (7,488 rows), validation 01.08.2017 – 31.07.2018 (1,841 rows); the Kaggle test year is not touched (check F).
- MAPE over all validation rows, and MAPE per product group. Also report the segments card 2 reports (days around public holidays, Kiel Week, Christmas; small segments are hints only).

## Decision rule
**Rule R** (team, 2026-12-02), against the best linear card so far = **card 2 without trend** (22.02%; check E):

- Adopt a version if its overall validation MAPE is **at least 0.5 points lower (≤ 21.52%)** and **no product group is more than 1 point worse** than card 2 without trend (bread 19.80, rolls 19.11, croissants 21.48, confectionery 24.91, cakes 19.61, seasonal bread 55.10).
- If both versions pass, keep the one with the lower overall MAPE. If neither passes, drop temperature.

**Report next to card 1** (information, not part of the rule): one table with the columns card 1 | card 2 without trend | card 7 (a) | card 7 (b), overall and per group. Card 1: 21.96% overall; bread 19.93, rolls 18.74, croissants 21.01, confectionery 25.45, cakes 19.58, seasonal bread 54.31. State plainly whether card 7 is also better than card 1.

What to look at in the result: the temperature columns are 0 on bread, rolls, cakes and seasonal bread, and every group already has its own weekday and month inputs, so the forecasts for those four groups should stay the same as card 2 without trend. Any change in overall MAPE then comes from croissants and confectionery only.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Checks 6, H and 8 in `checks/test_features.py` already cover the feature. New, in `checks/test_card07_mercy.py`:
- fixed inputs: 101 columns for (a), 105 for (b), no missing values;
- every validation row gets exactly one forecast (as check D in card 2);
- changing validation sales changes no forecast (leakage, as in card 2);
- forecasts for bread, rolls, cakes and seasonal bread equal those of card 2 without trend (to rounding);
- after the result is accepted: MAPE per group equals the logged value (as check E).

## Blocked by
Card 2 (done, 2026-12-08).
