# Card 1: End-to-end baseline

Labels: experiment

Status: closed (2026-12-02). Result: `experiments/LOG.md` (card 1), notebook `2_BaselineModel/card01-baseline.ipynb`. Changed vs. the card: baseline = average per product group × weekday × month (team decision 2026-12-02); the precipitation flag and check B moved to card 9.

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
An average per product group × weekday × month from the training years is a lag-free stand-in for today's practice (canvas block 4), works for any forecast length (validation year and Kaggle year) and gives the number every later card must beat (team decision 2026-12-02; replaces "same weekday last week").

## Change
Build the whole pipeline once, narrow but complete: load sales, weather and Kiel Week; left join by date; apply the data decisions (2014-05-05 removed, missing rows = not on offer, weather gaps filled); split by time (training Jul 2013 – Jul 2017, validation Aug 2017 – Jul 2018); baseline forecast = average turnover per (product group, weekday, month), learned on training only, for every (date, group) row of the validation year; MAPE per product group and over all rows, plus the segments from the plan; write a Kaggle file in the required format (`id,umsatz`, Kaggle id `YYMMDD` + group; averages from training + validation) but do **not** submit it. "Same weekday last week" is reported as a reference only, not as the baseline.

## Decision rule
Done when all checks are green and the baseline MAPE per product group is recorded in `experiments/LOG.md` (this becomes the known result for check E).

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: checks 5 (row counts after join and cleaning), 7 (split without overlap), 9 (baseline for every group), 10 (weekdays Monday–Sunday), C (Kaggle ids equal the template), D (validation predictions for every row, no extras), E (baseline MAPE equals the logged value), F (metrics on validation only).

## Blocked by
None (can start immediately).
