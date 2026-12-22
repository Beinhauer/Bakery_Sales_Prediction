# Card 13a (Phelgon): network lever "inputs"

Labels: experiment, ready-for-agent

Owner: Phelgon. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Lever card for the card-13 network ([020](020-card13-network.md)); decision 2026-12-15.
**Starts from card 13d** ([024](024-card13d-network-without-batchnorm.md)) instead of card 13: card 13 was not adopted because of its BatchNormalization layer (decision 2026-12-22). Where this card says "the card-13 network", read "the card-13d network".

## Hypothesis
To be filled in by Phelgon before the first run: which input change should help the network, and why.

## Change
**One input change** on top of the card-13 network; everything else stays the same (architecture, MSE, Adam 0.001, batch size 32, ≤ 300 epochs, early stopping patience 20, scaled sales, seeds 0, 1, 2). Examples: an additional feature from cards 4–9, or a different encoding (for example weekday and month as separate one-hots instead of × group, so the network forms the interactions itself). Phelgon writes the exact inputs here (names and count) **before** the first run. Every input must be known in advance (canvas block 6).

Notebook `3_Model/network/phelgon-inputs.ipynb`; runs appended to `3_Model/network/runs.csv`.

## Decision rule
**Rule R** against the **best card so far** (card 3, or card 13 if adopted), on the same validation rows as card 1, using the mean over the 3 seeds: at least 0.5 points lower overall, no product group more than 1 point worse, and the gain larger than the spread across seeds. If more than one input version is tried, all of them are logged and the number of versions is stated next to the result (each extra try on the validation year makes the best one look better). Reported next to card 1.

## Checks
All existing checks stay green. New: the input columns are fixed (names and count written out), no missing values, and the leakage check (check 8) for every new input.

## Blocked by
Card 13 ([020](020-card13-network.md)).
