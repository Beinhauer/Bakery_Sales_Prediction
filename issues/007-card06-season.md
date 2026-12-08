# Card 6: Month vs. meteorological season × product group

Labels: experiment, ready-for-agent

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.

## Hypothesis
Four meteorological seasons per product group instead of twelve months give steadier estimates with fewer inputs and lose little: croissants have a stable summer wave (July/August 1.3–1.9× the yearly mean), confectionery almost none (Mercy's time-series analysis).

## Change
In the card-2 model without trend (decision 2026-12-08), replace month × product group with meteorological season × product group (winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov; reference season per group fixed before the run).

## Decision rule
**Rule R** (team, 2026-12-02): adopt season if MAPE over all validation rows is at least 0.5 points lower than the card-2 model without trend and no product group is more than 1 point worse. Otherwise keep month.

## Checks
All existing checks stay green (`uv run python -m pytest checks`; on some Windows setups `uv run pytest checks` fails to start). Results only on the validation year (check F); the test year is not touched. New: one season value per row from the date alone, fixed list of categories, exactly one `1` per row before dropping the reference.

## Blocked by
Card 2.
