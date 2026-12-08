# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

<!--
## YYYY-MM-DD: <card id> <short title>
**Change vs. previous best:** <one line>
**Data / features:** <version or commit>
**Config / seed(s):** <...>
**Validation result:** <metric overall> (baseline: <metric>)
**By segment:** <metric per relevant group>
**Checks:** all passing / <which failed>
**Verdict:** adopted / rejected / inconclusive, with reason
**Commit:** <sha>
-->

## 2026-12-02: Card 1 End-to-end baseline (average per product group × weekday × month)
**Change vs. previous best:** first entry. Baseline = average turnover per (product group, weekday, month), no lags (team decision 2026-12-02).
**Data / features:** course files (sales, weather, Kiel Week), left join, 2014-05-05 removed, weather gaps filled; training 01.07.2013 – 31.07.2017 (7,488 rows), validation 01.08.2017 – 31.07.2018 (1,841 rows). Averages from training only (447 cells).
**Config / seed(s):** none (no randomness).
**Validation result:** MAPE 21.96% over all rows (baseline: this is the baseline).
**By segment:** per group: bread 19.93, rolls 18.74, croissants 21.01, confectionery 25.45, cakes 19.58, seasonal bread 54.31 (56 rows). Saturdays and Sundays 22.60 (536 rows); days around public holidays 32.27 (64); Kiel Week 19.35 (45, one Kiel Week); Christmas 24.–31.12. 35.79 (32); per weekday 18.42 (Fri) – 23.56 (Sun). Rolls forecast too high on 80% of days (median +14.5%), cakes on 73% (+10.3%), probably because the averages include the higher level before Aug 2015 (card 10 tests this). Seasonal bread: October 38 € forecast vs. 65 € actual.
**Reference (not a baseline):** "same weekday last week" on the 1,799 validation rows that have a value 7 days earlier: 22.00% overall vs. 21.75% for the card-1 average on the same rows. Per group (last week vs. average): bread 26.57 vs. 19.98, rolls 13.48 vs. 18.84, croissants 20.97 vs. 20.85, confectionery 26.25 vs. 25.18, cakes 19.77 vs. 19.77, seasonal bread 43.07 vs. 51.43.
**Checks:** all 56 passing (new: 5, 7, 8 for the baseline, 9, 10, C, D, E, F); check C ran against Kaggle's `test.csv` (1,830 ids).
**Review (2026-12-02, /review-results):** no blocking findings; check D now also compares with the row count of the raw file; reference "same weekday last week" added; level-shift claim softened. Open notes: one validation year without a spread; small segments (Kiel Week 45 rows, Christmas 32, seasonal bread 56) are hints only.
**Verdict:** accepted by Britta; adopted as the baseline every later card compares against. Kaggle file written (`2_BaselineModel/submission_card01_baseline.csv`), not submitted.
**Commit:** the commit "Card 1: end-to-end baseline (average per group × weekday × month)".

## 2026-12-08: Card 2 Linear regression: weekday × group + month × group + shared time trend
**Change vs. previous best:** linear regression instead of the card-1 cell averages; inputs added together: weekday × product group (41 one-hot columns, reference bread Monday), month × product group (58, reference January per group), one time trend shared by all groups (years since 01.07.2013).
**Data / features:** as card 1 (training 7,488 rows, validation 1,841 rows); `0_DataPreparation/group_month.py`, `2_BaselineModel/linear_model.py`, notebook `2_BaselineModel/card02-linear-regression.ipynb`.
**Config / seed(s):** scikit-learn `LinearRegression` (ordinary least squares, with intercept); no randomness.
**Validation result:** MAPE 23.11% over all rows (baseline card 1: 21.96%). Learned trend −10.80 € per year for every group, about −27 € on every validation forecast compared with the middle of the training years.
**By segment:** per group (card 2 vs. card 1): bread 26.62 vs. 19.93, rolls 14.07 vs. 18.74, croissants 21.20 vs. 21.01, confectionery 35.10 vs. 25.45, cakes 15.28 vs. 19.58, seasonal bread 43.95 vs. 54.31. Days around public holidays 39.98 vs. 32.27 (64 rows); Kiel Week 25.62 vs. 19.35 (45 rows, one Kiel Week); Christmas 38.01 vs. 35.79 (32 rows); small segments are hints only. Error on a typical day (median): bread −23%, confectionery −35%, seasonal bread −37% (too low); 1 negative forecast (seasonal bread 30.10.2017: −12.10 €, actual 64.64 €).
**Diagnosis (step-by-step search for the cause of a surprising result):** not a bug. Rows aligned (mean training residual per group exactly 0). Without the trend the same model gives 22.02% (bread 19.80, rolls 19.11, croissants 21.48, confectionery 24.91, cakes 19.61, seasonal bread 55.10), within 0.8 points of card 1 in every group, so the added-up month effects are fine. Without the trend, days around public holidays are 33.68 vs. 32.27 (hint for card 3). Without the trend, MAPE per weekday and per month stays within 1.23 points of card 1 (Friday +1.03, November +1.23, May −1.18), so no month is clearly worse: the added-up assumption holds on the validation year. Cause: the shared euro trend. Mean sales per Aug–Jul year (5 yearly averages, the last one from the validation year, looked at for this diagnosis only): rolls (430 → 370 €) and cakes (295 → 256 €) stayed about 10–15% lower from 2015/16; bread (129 → 112 €) and croissants (175 → 147 €) dipped and partly came back; confectionery (≈ 87–91 €) and seasonal bread stayed flat. This fits a step that differs by group better than one straight line, but does not prove it. The trend helped rolls and cakes in the one validation year; further ahead (Kaggle year) the line keeps falling.
**Checks:** all 73 passing. New: card 2 month × group and trend checks plus check 8 for them (`checks/test_features.py`); `checks/test_card02.py` (100/99 fixed inputs, checks 8, C, D for both versions, check E for the version without trend). The month checks went red on a deliberately broken version (wrong reference month, wrong month format).
**Review (2026-12-08, /review-results):** validity: no blocking findings (independent refit with numpy least squares gives the same predictions and MAPE; no leakage; same rows as card 1). Question: one blocking finding, fixed: the model without trend had been described as "as good as card 1". Notes fixed: wording of the level shift, limits, plain language, weekday/month tables for the model without trend, a stop with an error on a missing month category.
**Verdict:** not adopted (decision rule: lower than card 1 in every product group; fails in bread, croissants, confectionery). Team decision (Britta; of three options, no retry of the trend): the same model **without the trend** (99 inputs, 22.02%) is the comparison model for cards 3–9; the level shift is left to card 10. It is **not better** than card 1: slightly worse in 4 of 6 groups (at most 0.8 points) and 0.06 points worse overall; in the review's bootstrap over validation days every per-group difference lies within noise (95% intervals contain 0). It is the comparison model only, not a new best; card 1 remains the forecast to use. Kaggle file of the version without trend written (`2_BaselineModel/submission_card02_linear_no_trend.csv`, smallest forecast 52.48 €), not submitted.
**Commit:** the commit "Card 2: linear regression (not adopted); model without trend becomes the comparison model".
