# Card 9: + Precipitation yes/no

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Rain lowers sales, especially of take-away products.

## Change
Add the precipitation flag (from `Wettercode`, missing = no; data decision 2026-11-18) to the card-2 model without trend (decision 2026-12-08). Before building it, the team decides which `Wettercode` values count as precipitation (open since 2026-12-02); record the decision in `DECISIONS.md`.

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: check B (precipitation flag only 0/1; missing `Wettercode` → 0), moved here from card 1.

## Blocked by
Card 2; the team decides which weather codes count as precipitation.
