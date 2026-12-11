# Card 8 (Britta): Card 2 + sunny days × cakes

Labels: experiment, ready-for-agent

Status: closed (2026-12-11), **not adopted** (FAIL under the card-8 rule). Result: `experiments/LOG.md` (card 8, Britta), notebook `3_Model/britta-sun-cakes.ipynb`. Overall MAPE 22.02% (a, flag) and 21.97% (b, halves) vs. 22.02% for card 2 without trend; needs ≤ 21.52%. Cake MAPE (b) 19.61 → 19.37; no group worse. Second verdict (success rule vs. card 1 in every group): FAIL. Kaggle file (b, not submitted): `3_Model/submission_card08_britta_sun_cakes_halves.csv`. Whether (b) is a candidate for card 11 is open for the team.

Owner: Britta. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Detailed version of [Card 8](009-card08-sun-cakes.md) for the course step "card 2 plus your change"; same number, same comparison model, same rule. Card 009 is left unchanged.

## Hypothesis
Cakes (group 5) sell more on sunny days (cloud cover ≤ 2 octas), also within each season (hypothesis 4). Britta's week-4 analysis (`1_DatasetCharacteristics/britta-sun.ipynb`, all data up to July 2018) found the effect mainly in autumn (median +9%) and winter (+14%), not in spring (+4%, not significant) or summer (−2%). Sunny days are about a quarter of all cake days. The month inputs of card 2 already hold the season level, so the extra gain is expected to be small: to lower the overall MAPE by 0.5 points, the cake MAPE alone (357 of 1,841 validation rows) would have to drop by about 2.6 points.

## Change
One change on top of the **card-2 model without trend** (weekday × group + month × group, 99 inputs; decision 2026-12-08), two versions, each run separately (decision 2026-12-11):

- **(a) one flag:** `sun_x_cakes` = 1 on cake rows on a sunny day, else 0 (99 + 1 = 100 inputs).
- **(b) split by half-year:** `sun_x_cakes_sep_feb` (sunny cake rows in Sep–Feb, autumn + winter) and `sun_x_cakes_mar_aug` (Mar–Aug, spring + summer); they add up to (a) (99 + 2 = 101 inputs).

Sunny day = filled cloud cover `Bewoelkung` ≤ 2 octas (glossary), gaps filled by linear interpolation in `prepare_data.build_dataset` (decision 2026-11-18). Same model as card 2: scikit-learn `LinearRegression` (ordinary least squares, with intercept), no randomness. `2_BaselineModel/linear_model.py` is not edited; the new columns come from a new helper `3_Model/sun_model.py` that calls `design_matrix(rows, trend=False)` and appends them.
Notebook: `3_Model/britta-sun-cakes.ipynb`. Kaggle file: `3_Model/submission_card08_britta_sun_cakes_<version>.csv`.

## Validation and metric (same as card 2)
- Training 01.07.2013 – 31.07.2017 (7,488 rows), validation 01.08.2017 – 31.07.2018 (1,841 rows); the Kaggle test year is not touched (check F).
- MAPE over all validation rows, and MAPE per product group. Also the segments card 2 reports (small segments are hints only), and cake MAPE on sunny vs. non-sunny validation days.

## Decision rule
**Rule R** (team, 2026-12-02), against the best linear card so far = **card 2 without trend** (22.02%; check E), plus the card-8 condition:

- Adopt a version if its overall validation MAPE is **at least 0.5 points lower (≤ 21.52%)**, **no product group is more than 1 point worse** than card 2 without trend (bread 19.80, rolls 19.11, croissants 21.48, confectionery 24.91, cakes 19.61, seasonal bread 55.10), **and the cake MAPE drops** (< 19.61).
- If both versions pass, keep the one with the lower overall MAPE. If neither passes, sunny days × cakes is not added.

**Report next to card 1** (second verdict, success rule canvas block 4: lower than card 1 in every product group): one table with the columns card 1 | card 2 without trend | card 8 (a) | card 8 (b), overall and per group. Card 1: 21.96% overall; bread 19.93, rolls 18.74, croissants 21.01, confectionery 25.45, cakes 19.58, seasonal bread 54.31.

What to look at in the result: the new columns are 0 on every group except cakes, so the forecasts for bread, rolls, croissants, confectionery and seasonal bread must stay exactly those of card 2 without trend. Any change comes from cakes only.

## Checks
All existing checks stay green (`uv run python -m pytest checks`). Check 6 (no missing cloud cover after filling) in `checks/test_features.py` already covers the input. New, in `checks/test_card08_britta.py`, for both versions:
- fixed inputs: 100 columns for (a), 101 for (b), names written out, no missing values;
- the flag is 0/1, non-zero only on cake rows, 1 exactly when filled cloud cover ≤ 2; in (b) the two columns add up to (a) and each is 0 outside its months;
- hand-checked days from the raw weather file: 06.06.2016 (1 octa, June) and 16.01.2017 (0 octas, January) sunny; 15.01.2017 (5 octas) not; 04.10.2017 and 05.10.2017 (no weather row, filled to 4 and 2) not sunny / sunny;
- check D: one forecast for every validation row; check 8: changing validation sales changes no forecast;
- forecasts for all groups except cakes equal those of card 2 without trend (to rounding);
- check C for the Kaggle file;
- after the result is accepted: MAPE per group equals the logged value (check E).

## Blocked by
Card 2 (done, 2026-12-08).
