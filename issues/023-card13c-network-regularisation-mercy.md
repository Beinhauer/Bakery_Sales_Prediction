# Card 13c (Mercy): network lever "regularisation"

Labels: experiment, ready-for-agent

Owner: Mercy. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Lever card for the card-13 network ([020](020-card13-network.md)); decision 2026-12-15.
**Starts from card 13d** ([024](024-card13d-network-without-batchnorm.md)) instead of card 13: card 13 was not adopted because of its BatchNormalization layer (decision 2026-12-22). Where this card says "the card-13 network", read "the card-13d network".

## Hypothesis
To be filled in by Mercy before the first run. Background: regularisation keeps the network from learning noise in the training years (overfitting). It helps if card 13's training loss keeps falling while the validation loss rises.

## Change
**Only regularisation** changes; everything else is the card-13 network (inputs, architecture, MSE, Adam 0.001, batch size 32, ≤ 300 epochs, early stopping patience 20, scaled sales, seeds 0, 1, 2). Mercy chooses the kind and the values before the first run, for example dropout after each hidden layer (0.1, 0.2, 0.3) **or** an L2 penalty on the hidden layers (on a log scale, e.g. 0.0001, 0.001, 0.01). Budget: 3 seeds per value.

Notebook `3_Model/network/mercy-regularisation.ipynb`; runs appended to `3_Model/network/runs.csv`. Show the learning curves per value.

## Decision rule
Pick the value with the lowest mean validation MAPE over the 3 seeds. Then **rule R** against the **best card so far** (card 3, or card 13 if adopted), on the same validation rows as card 1: at least 0.5 points lower overall, no product group more than 1 point worse, and the gain larger than the spread across seeds. All values are logged, not only the best. Reported next to card 1.

## Checks
All existing checks stay green. New: the network contains exactly the chosen regularisation (dropout layers or L2 penalty with the logged value); every other setting equals card 13.

## Blocked by
Card 13 ([020](020-card13-network.md)).
