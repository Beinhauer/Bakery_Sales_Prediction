# Card 13: Neural network

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
A small neural network finds patterns (e.g. interactions) that the linear model misses (course step 3).

## Change
Same inputs as card 11, a small feed-forward network instead of linear regression. Tuning protocol fixed before the first run: search space (learning rate on a log scale, number of layers and units, dropout), random search, selection by validation MAPE averaged over 3 seeds, early stopping on validation loss with a fixed patience. Log every run (date, commit, configuration, seed, metrics per epoch and per group) in a CSV next to `experiments/LOG.md`. **Compute budget: open, set by the team before any tuning starts** (decision 2026-12-02).

## Decision rule
**Rule R** (team, 2026-12-02): adopt if MAPE over all validation rows is at least 0.5 points lower than the comparison model and no product group is more than 1 point worse. Otherwise reject. Compared with card 11, using the mean over 3 seeds; the improvement must also be larger than the spread across seeds.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched.

## Blocked by
Card 11; the team sets the compute budget.
