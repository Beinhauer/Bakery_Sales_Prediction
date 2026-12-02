# Card 2: Linear regression with weekday × product group and year trend

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
The weekly pattern per product group plus the 2015 level shift explain most of the variation in sales (course step 2, baseline model).

## Change
First model: linear regression with weekday × product group (42 one-hot values) and a year/trend input (data decision 2026-11-18). Everything else as in card 1.

## Decision rule
Adopt if MAPE on the validation year is lower than the card-1 baseline in **every** product group (canvas block 4). Otherwise investigate before any feature card starts.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. Checks A and 8 cover the features used.

## Blocked by
Card 1.
