# Neural network (card 13 and its levers)

Everything for the neural network lives in this folder.

- Card 13, the first network: [`issues/020-card13-network.md`](../../issues/020-card13-network.md). Notebook `card13-network.ipynb`, shared code `network_model.py`.
- Lever cards, each starting from the card-13 network:
  - 13a inputs (Phelgon): [`issues/021-card13a-network-inputs-phelgon.md`](../../issues/021-card13a-network-inputs-phelgon.md), notebook `phelgon-inputs.ipynb`
  - 13b learning rate (Britta): [`issues/022-card13b-network-learning-rate-britta.md`](../../issues/022-card13b-network-learning-rate-britta.md), notebook `britta-learning-rate.ipynb`
  - 13c regularisation (Mercy): [`issues/023-card13c-network-regularisation-mercy.md`](../../issues/023-card13c-network-regularisation-mercy.md), notebook `mercy-regularisation.ipynb`
- `runs.csv`: one row per training run (configuration, seed, losses per epoch, MAPE overall and per group). Only runs that change a decision are summarised in `experiments/LOG.md`.

Nothing has been built or run yet.
