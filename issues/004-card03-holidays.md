# Card 3: + Holiday category × product group (hypothesis 2)

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Open holidays, the day before a closure and the day after a closure differ from normal days, and differently per product group (training: bread 0.55× on open holidays, rolls/croissants/confectionery 1.65–1.80×).

## Change
Add the confirmed holiday feature (4 categories plus the 18 special-day interaction columns) to the card-2 model without trend (decision 2026-12-08).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Report the days around holidays separately (few cases: 3 open holidays in validation).

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. Check G covers the feature.

## Blocked by
Card 2.
