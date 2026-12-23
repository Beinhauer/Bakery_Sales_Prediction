# Card 13d: the card-13 network without BatchNormalization

Card: [`issues/024-card13d-network-without-batchnorm.md`](../../issues/024-card13d-network-without-batchnorm.md). This folder started as a copy of [`../network/`](../network/) (card 13) with one change: the `BatchNormalization` layer is removed in `network_model.py`. Card 13's folder keeps its own result.

- `card13d-network.ipynb`: sanity checks, 3 seeds, learning curves, rule R against card 3, Kaggle file.
- `network_model.py`: the network (input 117 → Dense 16 relu → Dense 16 relu → Dense 1). Checks: `checks/test_card13d_network.py`.
- `runs.csv`: one row per training run (seeds 0, 1, 2).
- `submission_card13d_network.csv`: Kaggle file, mean of the 3 validated networks, not submitted.

Status (2026-12-23): **not adopted**. Mean validation MAPE 21.43% (21.11–21.85) vs. 21.10% for card 3. The fix works: the network now trains to epoch 5–10 and forecasts as it trains, but with these inputs it reaches card 3's level, not better. It is the starting network of the lever cards 13a–13c, which start as copies of this folder.
