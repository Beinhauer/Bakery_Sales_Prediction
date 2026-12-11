# Card 3 (Phelgon): Card 2 + holiday category × product group

Labels: experiment, ready-for-agent

Owner: Phelgon. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Detailed version of [Card 3](004-card03-holidays.md) for the course step "card 2 plus your change" (decision 2026-12-11); same number, same comparison model, rule R plus a holiday condition. Card 004 is left unchanged.

## Hypothesis
Sales on public holidays, on the day before the shop closes and on the day after a closure differ from normal days, and differently per product group (hypothesis 2). Training years: open holidays bread 0.55×, rolls/croissants/confectionery 1.65–1.80×; day before a closure bread 1.66× (decision 2026-12-01). The comparison model has no holiday input and has its largest error on these days: MAPE 33.68% on the 64 validation rows around holidays, against 22.02% overall.

Only these 64 of 1,841 validation rows can change. To lower the overall MAPE by 0.5 points, their MAPE has to drop by about 14 points (to about 19%).

## Change
One change on top of the **card-2 model without trend** (weekday × group + month × group, 99 inputs; decision 2026-12-08), one version:

- the **18 interaction columns** `hg_<group>_<category>` for the special-day categories `day_before_closed`, `holiday_open`, `day_after` × product groups 1–6 (`one_hot_group_holiday(rows, drop_normal=True)` from `0_DataPreparation/holiday_feature.py`, confirmed 2026-12-02, check G). 99 + 18 = **117 inputs**. The 4 `hol_*` columns are not added: they are the sums of the interaction columns.

The columns depend only on the date (calendar + fixed list of closed holidays), so they are known in advance (canvas block 6) and cover every Kaggle test id. Same model as card 2: scikit-learn `LinearRegression` (ordinary least squares, with intercept), no randomness. `2_BaselineModel/linear_model.py` is not edited; the new columns come from a new helper `3_Model/holiday_model.py` that calls `design_matrix(rows, trend=False)` and appends them.
Notebook: `3_Model/phelgon-holidays.ipynb`. Kaggle file: `3_Model/submission_card03_phelgon_holidays.csv`.

Cases: training 11 / 17 / 16 days (day before a closure / open holiday / day after); validation 4 / 3 / 5 days (22 / 15 / 27 rows); Kaggle year 4 / 4 / 5 days. `hg_6_holiday_open` (seasonal bread on an open holiday) is never 1 in training, validation or the Kaggle year.

## Validation and metric (same as card 2)
- Training 01.07.2013 – 31.07.2017 (7,488 rows), validation 01.08.2017 – 31.07.2018 (1,841 rows); the Kaggle test year is not touched (check F).
- MAPE over all validation rows and per product group; the segments card 2 reports (small segments are hints only); MAPE on the days around holidays, also per category (day before / open holiday / day after).

## Decision rule
**Rule R** (team, 2026-12-02), against the best linear card so far = **card 2 without trend** (22.02%; check E), plus the card-3 condition (Phelgon, 2026-12-11):

- Adopt if the overall validation MAPE is **at least 0.5 points lower (≤ 21.52%)**, **no product group is more than 1 point worse** than card 2 without trend (bread 19.80, rolls 19.11, croissants 21.48, confectionery 24.91, cakes 19.61, seasonal bread 55.10), **and the MAPE on the days around holidays drops** (< 33.68%, 64 rows).
- Otherwise holidays × group is not added.

**Report next to card 1** (second verdict, success rule canvas block 4: lower than card 1 in every product group): one table with the columns card 1 | card 2 without trend | card 3, overall and per group. Card 1: 21.96% overall; bread 19.93, rolls 18.74, croissants 21.01, confectionery 25.45, cakes 19.58, seasonal bread 54.31; days around holidays 32.27%.

What to look at in the result: the new columns are 0 on every normal day, so the forecasts for all 1,777 normal validation rows must stay exactly those of card 2 without trend. Any change comes from the 64 special-day rows only.

## Checks
All existing checks stay green (`uv run python -m pytest checks`). Check G in `checks/test_features.py` already covers the holiday categories. New, in `checks/test_card03_phelgon.py`:
- fixed inputs: 117 columns, names written out, no missing values;
- the 18 new columns are 0/1, at most one 1 per row, all 0 on normal days; each 1 matches the row's product group;
- hand-checked validation days from the official calendar and the closed list: 03.10.2017 open holiday, 24.12.2017 day before a closure, 02.01.2018 day after a closure, 15.08.2017 normal;
- forecasts on normal days equal those of card 2 without trend (to rounding);
- check D: one forecast for every validation row; check 8: changing validation sales changes no forecast;
- check C for the Kaggle file;
- after the result is accepted: MAPE per group equals the logged value (check E).

## Blocked by
Card 2 (done, 2026-12-08).
