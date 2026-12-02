# Card 6: + Season × product group

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Croissants have a stable summer wave (July/August 1.3–1.9× the yearly mean); confectionery has almost none (Mercy's time-series analysis).

## Change
Add a month or season input per product group to the card-2 model. Choose month vs. meteorological season on the training data only and record the reason.

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: one season value per row from the date alone, fixed list of categories.

## Blocked by
Card 2.
