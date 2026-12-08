# Card 8: + Sunny days × cakes (hypothesis 4)

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Cakes (group 5) sell more on sunny days (cloud cover ≤ 2 octas), also within each season.

## Change
Add a sunny-day flag for cake rows to the card-2 model without trend (decision 2026-12-08).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. The cake MAPE must also drop.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: the flag is 0/1, only non-zero on cake rows, and 1 exactly when cloud cover ≤ 2 octas after filling (check 6).

## Blocked by
Card 2.
