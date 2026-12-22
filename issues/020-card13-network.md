# Card 13: Neural network with the adopted inputs

Labels: experiment, ready-for-agent

Status: closed (2026-12-22), **not adopted** (FAIL under rule R). Result: `experiments/LOG.md` (card 13), notebook `3_Model/network/card13-network.ipynb`, runs `3_Model/network/runs.csv`. Mean validation MAPE 29.88% over seeds 0–2 (28.09–32.65) vs. 21.10% for card 3; every group worse. Cause: `BatchNormalization` on the rare 0/1 inputs, so the network forecasts differently from how it trains and early stopping keeps epoch 1–2. Next: card 13d ([024](024-card13d-network-without-batchnorm.md)), the starting point of 13a–13c (decision 2026-12-22). Kaggle file (not submitted): `3_Model/network/submission_card13_network.csv` (mean of the 3 validated networks).

Part of the analysis plan [001](001-forecast-plan.md). Log the result in `experiments/LOG.md`.
Detailed version of [Card 13](014-card13-neural-network.md) (decision 2026-12-15). Card 014 is left unchanged as the general plan; this card fixes the first network. The levers are tuned afterwards in cards 13a–13c ([021](021-card13a-network-inputs-phelgon.md), [022](022-card13b-network-learning-rate-britta.md), [023](023-card13c-network-regularisation-mercy.md)).

## Hypothesis
With the same inputs, a small feed-forward neural network finds patterns the linear card 3 misses. For example, a weekday effect that depends on the month, or a holiday effect that differs between seasons. The linear model can only add effects up; the network can combine them (course step 3).

## Change
Same inputs and rows as **card 3** (the best card so far and the forecast to use, 21.10%), with a neural network instead of linear regression:

- **Inputs:** all features adopted so far = the **117 card-3 inputs**: weekday × group and month × group (99, the card-2 model without trend), plus the 18 holiday × group columns. Built with `design_matrix_hol` from `3_Model/holiday_model.py`, which is reused, not edited. Cards 7 and 8 were not adopted; cards 4, 5, 6, 9, 10 and 11 are still open.
- **Network** (Keras, TensorFlow): input (117) → `BatchNormalization` → `Dense(16, relu)` → `Dense(16, relu)` → `Dense(1)` (no activation).
- **Training:** loss MSE, optimizer Adam with the Keras default learning rate (0.001), Keras default batch size (32), at most **300 epochs**, early stopping on the validation loss with **patience 20** and `restore_best_weights=True`.
- **Scaling sales:** the target `Umsatz` is standardised with the mean and standard deviation of the **training rows only**. Forecasts are converted back to € before any MAPE is calculated.
- **Runs:** **3 seeds (0, 1, 2)** for this configuration. That is the compute budget for card 13 (team, 2026-12-15). Seed via `keras.utils.set_random_seed(seed)` (Python, NumPy and TensorFlow at once).

Folder: `3_Model/network/`. Shared code `3_Model/network/network_model.py`, notebook `3_Model/network/card13-network.ipynb`. Every run (date, card, commit, configuration, seed, training and validation loss per epoch, stopped epoch, MAPE overall and per group, runtime) goes into `3_Model/network/runs.csv`.

## Validation and metric (same rows as card 1)
- Training 01.07.2013 – 31.07.2017 (7,488 rows); validation 01.08.2017 – 31.07.2018 (1,841 rows, the same rows as cards 1–3); the Kaggle test year is not touched (check F).
- MAPE over all validation rows and per product group: mean and spread (min–max) over the 3 seeds. The segments that card 3 reports (days around holidays, normal days, Saturdays and Sundays, Kiel Week, Christmas, seasonal-bread season); small segments are hints only.
- Learning curves (training and validation loss per epoch) for each seed.
- ⚠️ **Known bias** (team decision 2026-12-15): early stopping watches the validation year, the same rows that decide the card. The stopped epoch is chosen with knowledge of these rows, so the result is slightly optimistic. Card 3 has no such choice. Say this next to the result.

## Decision rule
**Rule R** (team, 2026-12-02) against the **best card so far = card 3** (21.10%), on the same validation rows as card 1, using the **mean over the 3 seeds**:

- Adopt if the overall validation MAPE is **≤ 20.60%** (at least 0.5 points lower) **and** no product group is more than 1 point worse than card 3: bread ≤ 19.36, rolls ≤ 18.81, croissants ≤ 21.55, confectionery ≤ 25.74, cakes ≤ 20.22, seasonal bread ≤ 52.87;
- **and** the gain is larger than the spread across the 3 seeds (training protocol).
- Otherwise card 3 stays the best card; cards 13a–13c still start from this network, but compare against card 3.

**Report next to card 1** (success rule, canvas block 4: lower than card 1 in every group). One table with the columns card 1 | card 3 | card 13 (mean, min–max). Card 1: 21.96% overall; bread 19.93, rolls 18.74, croissants 21.01, confectionery 25.45, cakes 19.58, seasonal bread 54.31.

What to look at in the result: do the learning curves flatten, or does the validation loss rise while the training loss keeps falling (overfitting)? At which epoch does training stop for each seed? Are there negative forecasts (card 3 had one)? Does the spread across seeds swamp the difference to card 3?

## Checks
All existing checks stay green (`uv run python -m pytest checks`). New, in `checks/test_card13_network.py`:
- fixed inputs: 117 columns with the same names and order as card 3, no missing values;
- the network has exactly the layers above (BatchNormalization, Dense 16 relu, Dense 16 relu, Dense 1 linear), loss MSE, optimizer Adam, at most 300 epochs, patience 20;
- target scaling: mean and standard deviation come from the training rows only; scaling and converting back returns the original € values (to 1e-6);
- same seed → same forecasts (to 1e-4 €) on a short run (a few epochs, to keep the check fast);
- check D: one forecast for every validation row, no extra rows; check 8: changing validation sales changes no input;
- check F: no metric on the Kaggle year;
- `runs.csv` has one row per seed with all logged fields;
- after the result is accepted: mean MAPE per group equals the logged value (check E, with a tolerance for run-to-run noise).

## Blocked by
Card 3 (done, 2026-12-11). Replaces "card 11" from card 014 (team, 2026-12-15): the network uses the features adopted so far and can be re-run once card 11 is done.
