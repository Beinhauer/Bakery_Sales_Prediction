# Card 5: + New Year's Eve input

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
The New Year's Eve peak (cakes 2–4× normal) recurs every year and can be predicted from the date (data decision 2026-11-18).

## Change
Add a New Year's Eve flag (per product group) to the card-2 model without trend (decision 2026-12-08).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Report Christmas / New Year's Eve separately.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: the flag is 1 exactly on 31 December of each year.

## Blocked by
Card 2.
