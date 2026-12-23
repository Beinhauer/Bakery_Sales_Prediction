# Card 13c (Mercy): network lever "regularisation"

Labels: experiment, ready-for-agent

Status: closed (2026-12-23), **not adopted** (FAIL under rule R); hypothesis not supported. Result: `experiments/LOG.md` (card 13c), notebook `3_Model/network_13c/mercy-regularisation.ipynb`, runs `3_Model/network_13c/runs.csv`. Mean validation MAPE 20.98% over seeds 0–2 (19.77–22.48) vs. 21.10% for card 3; bread, confectionery and seasonal bread more than 1 point worse; gain +0.12 smaller than the seed spread 2.71. Diagnosis: dropout pulls the forecasts toward the overall average (rolls and cakes too low, confectionery and seasonal bread too high), which in the validation year partly offsets the level drop of rolls and cakes. Kaggle file (not submitted): `3_Model/network_13c/submission_card13c_network.csv`.

Owner: Mercy. Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Lever card for the card-13 network ([020](020-card13-network.md)); decision 2026-12-15.
**Starts from card 13d** ([024](024-card13d-network-without-batchnorm.md)) instead of card 13: card 13 was not adopted because of its BatchNormalization layer (decision 2026-12-22). Where this card says "the card-13 network", read "the card-13d network".

## Hypothesis
Written by Mercy on 2026-12-23, before the first run. Background: regularisation keeps the network from learning noise in the training years (overfitting). It helps if the training loss keeps falling while the validation loss rises.

Without BatchNormalization (card 13d), the network can train for many epochs. Most of the 117 inputs are rare 0/1 columns; some holidays fall on only a handful of training days. With many epochs, the network can memorise those single days in the training years instead of learning patterns that repeat. **Dropout 0.2 after each hidden layer** helps against this: in each training step it randomly switches off 20% of the neurons in each layer, so the network has to spread what it learns over several neurons and relies less on one-off days.

- **Expected compared with card 13d:** a smaller gap between training and validation loss, a later stopping epoch, and a lower validation MAPE. The gain should show mainly in the small, noisy groups (seasonal bread, confectionery) and on days around holidays.
- **What would prove me wrong:** card 13d's learning curves show no overfitting, i.e. the validation loss does not rise while the training loss keeps falling. Then dropout has nothing to fix. With only 16 neurons per layer, it might even make the forecast slightly worse, because the network becomes too simple (underfitting).

## Change
**Only regularisation** changes; everything else is the card-13d network (inputs, architecture without BatchNormalization, MSE, Adam 0.001, batch size 32, ≤ 300 epochs, early stopping patience 20, scaled sales, seeds 0, 1, 2).

**Chosen by Mercy (2026-12-23), fixed before the first run:** `Dropout(0.2)` after each of the two hidden layers, i.e. input (117) → `Dense(16, relu)` → `Dropout(0.2)` → `Dense(16, relu)` → `Dropout(0.2)` → `Dense(1)`. **One value only** (0.2): 3 runs (seeds 0, 1, 2) instead of 9, and fewer looks at the validation year. Not tested: other dropout rates and L2.

Note for the guard check: Keras uses dropout only during training, so the reported training loss is higher than the error of the finished network, and the guard "training rows in prediction mode ≤ 1.25 × reported training loss" passes more easily. Say this next to the result.

Folder `3_Model/network_13c/`, a copy of `3_Model/network_13d/` (a card starts as a copy of the folder it builds on, so a finished card keeps its result): notebook `mercy-regularisation.ipynb`, its own `runs.csv`. Show the learning curves per value. (Originally planned as a notebook in `3_Model/network/`; changed 2026-12-23 when card 13d got its own folder.)

## Decision rule
One value only (dropout 0.2), so there is no choice between values; the mean validation MAPE over the 3 seeds is the result. Then **rule R** against the **best card so far** (card 3, or card 13 if adopted), on the same validation rows as card 1: at least 0.5 points lower overall, no product group more than 1 point worse, and the gain larger than the spread across seeds. All values are logged, not only the best. Reported next to card 1.

## Checks
All existing checks stay green. New: the network contains exactly two `Dropout(0.2)` layers, one after each hidden layer, and no L2 penalty; every other setting equals card 13d.

## Blocked by
Card 13d ([024](024-card13d-network-without-batchnorm.md)); card 13 ([020](020-card13-network.md)) is done (2026-12-22).
