# Card 2: Linear regression with weekday × product group, month × product group and year trend

Labels: experiment

Status: closed (2026-12-08), **not adopted**. Result: `experiments/LOG.md` (card 2), notebook `2_BaselineModel/card02-linear-regression.ipynb`. The shared trend pushed bread, confectionery and seasonal bread far too low. Team decision 2026-12-08: the same model **without the trend** (99 inputs, validation MAPE 22.02%) is the "card-2 model without trend" that cards 3–9 build on and compare with. It is **not better** than card 1: slightly worse in 4 of 6 groups (at most 0.8 points) and 0.06 points worse overall; in the review's bootstrap over validation days every per-group difference lies within noise (95% intervals contain 0). It is the comparison model only, not a new best; card 1 remains the forecast to use.

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
The calendar pattern of the card-1 baseline (weekday and month per product group) plus a year trend explains most of the variation and corrects the 2015 level shift (card 1 forecasts rolls and cakes too high on most validation days). As separate (additive) effects, each weekday and each month effect is learned from many days, so the estimates are steadier than the card-1 cell averages (seasonal bread: as few as 1 training day per cell).

## Change
First model: linear regression on turnover with three sets of inputs, added together (team decision 2026-12-08):
- weekday × product group: 42 categories from check A, 41 columns (reference bread Monday);
- month × product group: one-hot per (group, month) for every combination that occurs (seasonal bread only Oct–Jan), with January as the reference month in every group, so 64 − 6 = 58 columns;
- a year/trend input (data decision 2026-11-18).

Not the three-way weekday × month × group (that would mostly rebuild the card-1 averages). The model assumes the weekly shape is the same in every month and that effects are in euros, not percent; report the MAPE per weekday and per month so a violation shows up. Everything else as in card 1.

## Decision rule
Adopt if MAPE on the validation year is lower than the card-1 baseline (logged in `experiments/LOG.md`) in **every** product group (canvas block 4). Otherwise investigate before any feature card starts.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. Checks A and 8 cover the weekday feature. New: month × product group has a fixed list of categories (months January–December), exactly one `1` per row before dropping the reference, every used combination present in training, and the month comes from the date alone.

## Blocked by
Card 1.
