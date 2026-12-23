# Card 13c (Mercy): the card-13d network with dropout 0.2

Card: [`issues/023-card13c-network-regularisation-mercy.md`](../../issues/023-card13c-network-regularisation-mercy.md). This folder started as a copy of [`../network_13d/`](../network_13d/) with one change: a `Dropout(0.2)` layer after each hidden layer in `network_model.py`.

- `mercy-regularisation.ipynb`: sanity checks, 3 seeds, learning curves, rule R against card 3, hypothesis check against card 13d, diagnosis, Kaggle file.
- `network_model.py`: the network (input 117 → Dense 16 relu → Dropout 0.2 → Dense 16 relu → Dropout 0.2 → Dense 1). Checks: `checks/test_card13c_mercy_network.py`.
- `runs.csv`: one row per training run (seeds 0, 1, 2).
- `submission_card13c_network.csv`: Kaggle file, mean of the 3 validated networks, not submitted.

Status (2026-12-23): **not adopted**. Mean validation MAPE 20.98% (19.77–22.48) vs. 21.10% for card 3; bread, confectionery and seasonal bread more than 1 point worse. The hypothesis is not supported: card 13d did not overfit, so dropout had nothing to fix. The better rolls and cakes come from dropout pulling the forecasts toward the overall average (big groups too low, small groups too high), which happens to offset the drop in rolls and cakes sales since 2015 (notebook section 7).
