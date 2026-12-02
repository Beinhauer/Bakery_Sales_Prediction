# Card 10: Train from August 2015 only

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Because sales are about 10–15% lower from Aug 2015, training only on the later years forecasts better (data decision 2026-11-18: validation decides).

## Change
Same model as card 11, with training from 01.08.2015 instead of 01.07.2013 (and no year trend if it becomes constant).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Compared with card 11. Also report Kiel Week and Christmas, because this drops 2 of the 4 training Kiel Weeks.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. Check 7 still holds for the shorter training period.

## Blocked by
Card 11.
