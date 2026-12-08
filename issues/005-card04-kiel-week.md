# Card 4: + Kiel Week × product group (hypothesis 1)

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Average daily sales are higher during Kiel Week than on comparable days.

## Change
Add a Kiel Week flag per product group to the card-2 model without trend (decision 2026-12-08).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Report Kiel Week days separately; validation has only 1 Kiel Week, so treat the segment result as a hint.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: the Kiel Week flag is 0/1, one per (date, group), and equals the Kiel Week file's dates (223 rows; check 5).

## Blocked by
Card 2.
