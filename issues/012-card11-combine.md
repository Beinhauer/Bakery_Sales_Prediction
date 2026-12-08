# Card 11: Combine the winning features

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
The features adopted in cards 3–9 add up.

## Change
Card-2 model plus every feature adopted in cards 3–9 (each in its adopted version). Report results with and without the weather inputs (canvas block 6).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Compared with the card-2 model without trend. Because that model is not better than card 1, also report the result next to card 1: the success rule (canvas block 4) needs a lower MAPE than card 1 in **every** product group. If the combination is worse than the best single card, drop features one at a time and record which.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched.

## Blocked by
Cards 3, 4, 5, 6, 7, 8 and 9.
