# Card 1: End-to-end baseline

Labels: experiment

Status: closed (2026-12-02). Result: `experiments/LOG.md` (card 1), notebook `2_BaselineModel/card01-baseline.ipynb`. Changed vs. the card: baseline = average per product group × weekday × month (team decision 2026-12-02); the precipitation flag and check B moved to card 9.

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
"Same weekday last week" is a fair stand-in for today's practice (canvas block 4) and gives the number every later card must beat.

## Change
Build the whole pipeline once, narrow but complete: load sales, weather and Kiel Week; left join by date; apply the data decisions (2014-05-05 removed, missing rows = not on offer, weather gaps filled, precipitation yes/no); split by time (training Jul 2013 – Jul 2017, validation Aug 2017 – Jul 2018); baseline forecast = same weekday last week for every (date, group) row of the validation year; MAPE per product group and over all rows, plus the segments from the plan; write a Kaggle file in the required format (`id,umsatz`, Kaggle id `YYYYMMDD` + group) but do **not** submit it. Rows where last week's value is missing (no-sale day, group not on offer): propose a fallback (e.g. two weeks before), report how many rows it affects, and ask the team before fixing it.

## Decision rule
Done when all checks are green and the baseline MAPE per product group is recorded in `experiments/LOG.md` (this becomes the known result for check E).

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: checks 5 (row counts after join and cleaning), 7 (split without overlap), 9 (baseline for every group), 10 (weekdays Monday–Sunday), B (precipitation 0/1), C (Kaggle ids equal the template), D (validation predictions for every row, no extras), E (baseline MAPE equals the logged value), F (metrics on validation only).

## Blocked by
None (can start immediately).
