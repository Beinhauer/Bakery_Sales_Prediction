# Card 14: Forecast ranges

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
The manager needs a range, not only one number (canvas block 1).

## Change
Add an 80% range per product group to the best model's forecasts, from its validation errors (e.g. quantiles of the relative errors). Report how many validation rows fall inside.

## Decision rule
Done when about 80% (±5 points) of validation rows fall inside the range in every product group; otherwise widen per group and record it.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: lower end ≤ forecast ≤ upper end on every row; all ends > 0.

## Blocked by
Card 11 (use card 13's model if it was adopted).
