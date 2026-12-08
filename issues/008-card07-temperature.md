# Card 7: + Temperature × product group (straight line vs. bands)

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Croissants rise with temperature beyond the season effect; confectionery hardly reacts (decision 2026-12-01; within-month correlation only +0.14 for croissants).

## Change
On top of the card-2 model without trend (decision 2026-12-08) (which already contains month × product group, the season input the temperature feature needs), two versions: (a) the straight-line columns for croissants and confectionery, (b) the 6 non-reference temperature band columns. Report both with and without weather (canvas block 6).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Compared with the card-2 model without trend. If both versions pass, keep the one with the lower MAPE; if neither passes, drop temperature.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. Checks 6, H and 8 cover the feature.

## Blocked by
Card 2.
