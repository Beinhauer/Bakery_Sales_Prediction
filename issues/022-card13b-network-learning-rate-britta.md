# Card 13b (Britta): network lever "learning rate"

Labels: experiment, ready-for-agent

Owner: Britta. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Lever card for the card-13 network ([020](020-card13-network.md)); decision 2026-12-15.
**Starts from card 13d** ([024](024-card13d-network-without-batchnorm.md)) instead of card 13: card 13 was not adopted because of its BatchNormalization layer (decision 2026-12-22). Where this card says "the card-13 network", read "the card-13d network".

## Hypothesis
To be filled in by Britta before the first run. Background: the Keras default (0.001) is a general guess. A learning rate that is too high makes the loss jump around; one that is too low stops early before the network has learned enough.

## Change
**Only the Adam learning rate** changes; everything else is the card-13 network (inputs, architecture, MSE, batch size 32, ≤ 300 epochs, early stopping patience 20, scaled sales, seeds 0, 1, 2). The values are tried on a **log scale**. Proposed: 0.0001, 0.0003, 0.001 (card 13), 0.003, 0.01. Britta fixes the list here before the first run. Budget: 3 seeds per value.

Notebook `3_Model/network/britta-learning-rate.ipynb`; runs appended to `3_Model/network/runs.csv`. Show the learning curves per value.

## Decision rule
Pick the value with the lowest mean validation MAPE over the 3 seeds. Then **rule R** against the **best card so far** (card 3, or card 13 if adopted), on the same validation rows as card 1: at least 0.5 points lower overall, no product group more than 1 point worse, and the gain larger than the spread across seeds. All values are logged, not only the best; picking the best of several values on the validation year makes it look slightly better. Reported next to card 1.

## Checks
All existing checks stay green. New: the optimizer's learning rate equals the logged value; every other setting equals card 13.

## Blocked by
Card 13 ([020](020-card13-network.md)).
