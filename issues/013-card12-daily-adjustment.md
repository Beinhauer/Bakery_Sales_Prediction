# Card 12: Daily adjustment with today's sales (question 2)

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
For a forecast one day ahead, today's sales (known after closing) improve the forecast beyond the weekly plan.

## Change
Daily-adjustment horizon (1 day): add the last known day's sales of the same product group to the card-11 model. Compare with the card-11 model on the same rows. Reported for the manager's daily adjustment only: this model needs the previous day's sales, which do not exist for the Kaggle year, so it is **not** used for the Kaggle submission (team decision 2026-12-08). Card 1's reference ("same weekday last week" beats the average for rolls, 13.5% vs. 18.8%) suggests recent sales carry information.

## Decision rule
Worth it if MAPE drops by at least 1 point in at least half of the product groups (approved with the card list, 2026-12-02).

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: changing sales from the forecast day onward changes no input (check 8 for the daily horizon).

## Blocked by
Card 11.
