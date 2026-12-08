# Card 15: Final test run and Kaggle submission

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
The chosen model holds up on the unseen test year (Aug 2018 – Jul 2019).

## Change
Retrain the chosen **lag-free** model (card 11, or card 13 if adopted, with the training period adopted in card 10; not the card-12 daily-adjustment model, team decision 2026-12-08) on training + validation; predict the Kaggle year; submit **once**. No decision is changed after seeing the score.

## Decision rule
Done when submitted once and the Kaggle score plus the validation scores are recorded in `experiments/LOG.md`.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Check C (ids equal the Kaggle template, no missing values, all > 0).

## Blocked by
Cards 10, 12, 13 and 14.
