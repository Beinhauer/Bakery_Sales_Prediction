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
