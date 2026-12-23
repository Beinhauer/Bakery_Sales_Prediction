# Card 13d: the card-13 network without BatchNormalization

Labels: experiment, ready-for-agent

Status: closed (2026-12-23), **not adopted** (FAIL under rule R). Result: `experiments/LOG.md` (card 13d), notebook `3_Model/network_13d/card13d-network.ipynb`, runs `3_Model/network_13d/runs.csv`. Mean validation MAPE 21.43% over seeds 0–2 (21.11–21.85) vs. 21.10% for card 3; bread and seasonal bread more than 1 point worse. The fix works (best epochs 5–10, guard ratio 0.96, no overfitting); the network reaches card 3's level but not better. Stays the starting point of 13a–13c. Kaggle file (not submitted): `3_Model/network_13d/submission_card13d_network.csv`.

Owner: the team (2026-12-23). Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Follows card 13 ([020](020-card13-network.md)), which was not adopted (2026-12-22): its `BatchNormalization` layer on the rare 0/1 inputs makes the network forecast its own training rows much worse than its training loss says, so early stopping keeps epoch 1–2 (diagnosis in `experiments/LOG.md`, card 13). Decision 2026-12-22: this card becomes the starting point of the lever cards 13a–13c ([021](021-card13a-network-inputs-phelgon.md), [022](022-card13b-network-learning-rate-britta.md), [023](023-card13c-network-regularisation-mercy.md)).

## Hypothesis
Without `BatchNormalization`, training and prediction agree, the network trains past epoch 2 and can use what it learns. With the same inputs it may then find combinations of effects that the linear card 3 misses.

## Change
Card 13 with **one change**: the `BatchNormalization` layer is removed. The inputs are already 0/1 columns, so they need no scaling.

- **Inputs:** the 117 card-3 inputs (`design_matrix_hol` from `3_Model/holiday_model.py`, reused, not edited).
- **Network:** input (117) → `Dense(16, relu)` → `Dense(16, relu)` → `Dense(1)` (no activation).
- **Training and target scaling:** as card 13 (MSE, Adam 0.001, batch 32, at most 300 epochs, early stopping on the validation loss with patience 20 and best weights restored; sales standardised with the training mean and standard deviation).
- **Runs:** 3 seeds (0, 1, 2), the compute budget per configuration (decision 2026-12-15).

Folder: `3_Model/network_13d/`, which starts as a copy of `3_Model/network/` (a finished card keeps its result). Runs go into its own `runs.csv`.

## Validation and metric
As card 13: training 01.07.2013 – 31.07.2017 (7,488 rows), validation 01.08.2017 – 31.07.2018 (1,841 rows); the Kaggle year is not touched. MAPE overall and per group, mean and min–max over the 3 seeds, the card-3 segments, learning curves per seed, stopped epoch, negative forecasts.

⚠️ **Known bias:** early stopping watches the validation year (as in card 13). In addition, the card-13 diagnosis already trained this network once on the validation year (seed 0, 12 epochs, no early stopping): validation loss about 0.141 (standardised MSE) vs. 0.140 for card 3. This is one more look at the validation year; say it next to the result.

## Decision rule
Rule R against the **best card so far = card 3** (21.10%), mean over the 3 seeds, exactly as card 13: overall ≤ 20.60% **and** no group more than 1 point worse than card 3 (bread ≤ 19.36, rolls ≤ 18.81, croissants ≤ 21.55, confectionery ≤ 25.74, cakes ≤ 20.22, seasonal bread ≤ 52.87) **and** the gain is larger than the spread across seeds. Reported next to card 1 (success rule, canvas block 4) and card 13.

## Checks
All existing checks stay green. The card-13 checks are copied for this network (`checks/test_card13d_network.py`), with the layer check changed to Dense 16 relu → Dense 16 relu → Dense 1 linear, and:
- the guard from card 13 **without** the `xfail` mark: the MSE on the training rows in prediction mode is at most 1.25 × the last reported training loss (short run);
- check E once the result is accepted.

## Blocked by
Card 13 (done, 2026-12-22).
