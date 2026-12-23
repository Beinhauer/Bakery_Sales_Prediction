"""Checks for experiment card 13c (Mercy): the card-13d network with dropout 0.2 after each hidden layer.

Card: issues/023-card13c-network-regularisation-mercy.md (decision 2026-12-23). Model code:
3_Model/network_13c/network_model.py, a copy of 3_Model/network_13d/network_model.py with one change (a
Dropout(0.2) layer after each of the two hidden layers). Copied from checks/test_card13d_network.py; differences:
- the layer check is Dense 16 relu -> Dropout 0.2 -> Dense 16 relu -> Dropout 0.2 -> Dense 1 linear, and no Dense
  layer has an L2 (or any other) penalty;
- runs.csv and the Kaggle file are the ones in 3_Model/network_13c/, card id "13c".
Note on guard I: Keras uses dropout only in training, so the reported training loss is higher than the error of the
finished network and the guard passes more easily (written on the card).

The card folders all contain a file called `network_model.py`. To keep them apart in one pytest run, this file loads
the card-13c module directly from its path under the name `network_model_13c`.

Checkpoints:
- Features: fixed inputs (117 columns, same names and order as card 3), no missing values.
- Model: exactly the layers, loss, optimizer, epochs and patience of the card.
- Target scaling: mean and standard deviation from the training rows only; scaling and back returns the € values.
- Reproducibility: the same seed gives the same forecasts (short run of a few epochs).
- Predictions, check D: one finite prediction for every validation row (1,841 rows), same order.
- Check 8 (prediction time): changing validation sales changes no input and no prediction of a trained network.
  (Early stopping does watch validation sales: the known bias written on the card.)
- Check F: no metric outside the validation year; training refuses rows of the Kaggle year.
- Guard I: the training rows are forecast in prediction mode about as well as the training loss says.
- Check C: Kaggle file = mean forecast of the 3 validated networks, Kaggle's ids, all > 0.
- runs.csv: one row per seed (0, 1, 2) of the card-13c configuration with all logged fields.
- Check E (known result): added after the result is accepted.

Run all checks with: uv run python -m pytest checks
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
for folder in ("0_DataPreparation", "2_BaselineModel", "3_Model"):
    if str(ROOT / folder) not in sys.path:
        sys.path.insert(0, str(ROOT / folder))
from holiday_model import design_matrix_hol  # noqa: E402
from prepare_data import build_dataset, split_by_time  # noqa: E402

CARD_FOLDER = ROOT / "3_Model" / "network_13c"
# Card 023 (= card 024 + dropout 0.2 after each hidden layer).
N_INPUTS = 117
UNITS = 16
MAX_EPOCHS = 300
PATIENCE = 20
LEARNING_RATE = 0.001
SEEDS = [0, 1, 2]
LAYERS = "Dense16relu-Dropout0.2-Dense16relu-Dropout0.2-Dense1"
DROPOUT_RATE = 0.2
# experiments/LOG.md (cards 1-3): training 7,488 rows, validation 01.08.2017 - 31.07.2018 has 1,841 rows.
N_TRAINING_ROWS = 7488
N_VALIDATION_ROWS = 1841
RUNS_CSV = CARD_FOLDER / "runs.csv"
RUN_FIELDS = [
    "date", "card", "commit", "config", "seed", "train_loss", "val_loss", "stopped_epoch", "best_epoch",
    "mape_overall", "mape_1", "mape_2", "mape_3", "mape_4", "mape_5", "mape_6", "runtime_s",
]  # fmt: skip


@pytest.fixture(scope="module")
def nm():
    path = CARD_FOLDER / "network_model.py"
    assert path.exists(), f"{path} missing: card 13c not implemented yet"
    spec = importlib.util.spec_from_file_location("network_model_13c", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["network_model_13c"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def split():
    return split_by_time(build_dataset())


@pytest.fixture(scope="module")
def short_run(nm, split):
    """A short training run (3 epochs) to keep the checks fast."""
    train, val = split
    return nm.train_network(train, val, seed=0, epochs=3)


@pytest.fixture(scope="module")
def val_pred(nm, split, short_run):
    _, val = split
    return nm.predict_network(short_run, val)


def test_module_is_the_card_13c_copy(nm):
    """The model code comes from the card-13c folder, not from another card's folder."""
    assert Path(nm.__file__).resolve() == (CARD_FOLDER / "network_model.py").resolve()
    assert nm.RUNS_CSV.resolve() == RUNS_CSV.resolve()


def test_fixed_inputs(nm, split):
    """Features: the 117 card-3 inputs, same names and order as card 3, no missing values, numbers only."""
    train, val = split
    assert len(train) == N_TRAINING_ROWS and len(val) == N_VALIDATION_ROWS
    X = nm.network_inputs(train)
    assert X.shape == (N_TRAINING_ROWS, N_INPUTS)
    assert list(X.columns) == list(design_matrix_hol(train).columns)
    assert list(nm.network_inputs(val).columns) == list(X.columns)
    assert list(nm.network_inputs(val.head(3)).columns) == list(X.columns)
    assert X.notna().all().all()
    assert all(np.issubdtype(t, np.floating) for t in X.dtypes)
    np.testing.assert_array_equal(X.to_numpy(), design_matrix_hol(train).to_numpy(float))


def test_network_has_the_layers_of_the_card(nm):
    """Model: 117 -> Dense 16 relu -> Dropout 0.2 -> Dense 16 relu -> Dropout 0.2 -> Dense 1 linear; MSE, Adam."""
    import keras

    model = nm.build_network(N_INPUTS)
    assert model.input_shape == (None, N_INPUTS)
    layers = model.layers
    assert [type(layer).__name__ for layer in layers] == ["Dense", "Dropout", "Dense", "Dropout", "Dense"]
    dense = [layer for layer in layers if isinstance(layer, keras.layers.Dense)]
    dropout = [layer for layer in layers if isinstance(layer, keras.layers.Dropout)]
    assert [layer.units for layer in dense] == [UNITS, UNITS, 1]
    assert [layer.activation.__name__ for layer in dense] == ["relu", "relu", "linear"]
    assert [layer.rate for layer in dropout] == [DROPOUT_RATE, DROPOUT_RATE]
    # Only dropout: no L2 (or other) penalty on any weights.
    for layer in dense:
        assert layer.kernel_regularizer is None and layer.bias_regularizer is None
        assert layer.activity_regularizer is None
    assert nm.CONFIG["dropout"] == DROPOUT_RATE
    loss = model.loss
    assert loss in ("mse", "mean_squared_error") or isinstance(loss, keras.losses.MeanSquaredError)
    assert isinstance(model.optimizer, keras.optimizers.Adam)
    assert float(model.optimizer.learning_rate) == pytest.approx(LEARNING_RATE)
    assert nm.CONFIG["layers"] == LAYERS


def test_training_settings_of_the_card(nm):
    """Model: at most 300 epochs, batch size 32, early stopping on validation loss, patience 20, best weights."""
    assert nm.MAX_EPOCHS == MAX_EPOCHS
    assert nm.BATCH_SIZE == 32
    stop = nm.early_stopping()
    assert stop.monitor == "val_loss"
    assert stop.patience == PATIENCE
    assert stop.restore_best_weights is True


def test_target_scaling_uses_training_rows_only(nm, split):
    """Target scaling: mean and std from training rows only; changing validation sales changes nothing."""
    train, val = split
    scaler = nm.TargetScaler().fit(train["Umsatz"])
    assert scaler.mean == pytest.approx(train["Umsatz"].mean(), rel=1e-12)
    assert scaler.std == pytest.approx(train["Umsatz"].std(ddof=0), rel=1e-12)
    # Mean and std over training + validation differ, so a scaler fitted on all rows would fail above.
    assert abs(pd.concat([train, val])["Umsatz"].mean() - scaler.mean) > 1
    z = scaler.transform(train["Umsatz"])
    assert z.mean() == pytest.approx(0, abs=1e-9) and z.std() == pytest.approx(1, abs=1e-9)
    np.testing.assert_allclose(scaler.inverse(scaler.transform(val["Umsatz"])), val["Umsatz"], atol=1e-6)


def test_short_run_uses_training_scaler(short_run, split):
    """Target scaling: the trained run carries the scaler of the training rows."""
    train, _ = split
    assert short_run.scaler.mean == pytest.approx(train["Umsatz"].mean(), rel=1e-12)


def test_same_seed_gives_same_forecasts(nm, split, val_pred):
    """Reproducibility: training again with the same seed gives the same forecasts (to 1e-4 €)."""
    train, val = split
    again = nm.predict_network(nm.train_network(train, val, seed=0, epochs=3), val)
    np.testing.assert_allclose(again["prediction"].values, val_pred["prediction"].values, atol=1e-4)


def test_validation_predictions_cover_every_row(split, val_pred):
    """Check D: one finite prediction in € for every one of the 1,841 validation rows, same order."""
    _, val = split
    keys = ["Datum", "Warengruppe"]
    assert len(val_pred) == N_VALIDATION_ROWS
    assert not val_pred.duplicated(keys).any()
    pd.testing.assert_frame_equal(val_pred[keys].reset_index(drop=True), val[keys].reset_index(drop=True))
    assert np.isfinite(val_pred["prediction"]).all()
    # Converted back to €: the forecasts lie on the € scale, not the standardised one (training mean ≈ 200 €).
    assert val_pred["prediction"].mean() > 50


def test_changing_validation_sales_changes_no_input_or_prediction(nm, split, short_run, val_pred):
    """Check 8: validation sales reach no input and no prediction of a trained network."""
    _, val = split
    changed = val.assign(Umsatz=val["Umsatz"] * 10)
    pd.testing.assert_frame_equal(nm.network_inputs(changed), nm.network_inputs(val))
    again = nm.predict_network(short_run, changed)
    np.testing.assert_array_equal(again["prediction"].values, val_pred["prediction"].values)


def test_no_metric_outside_validation_year(nm, split, short_run):
    """Check F: metrics are refused on training rows; training refuses rows after 31.07.2018 (Kaggle year)."""
    train, val = split
    with pytest.raises(ValueError):
        nm.network_metrics(nm.predict_network(short_run, train.tail(50)))
    kaggle_like = val.tail(6).assign(Datum=pd.Timestamp("2018-08-01"))
    with pytest.raises(ValueError):
        nm.train_network(train, pd.concat([val, kaggle_like]), seed=0, epochs=1)
    with pytest.raises(ValueError):
        nm.train_network(pd.concat([train, kaggle_like]), val, seed=0, epochs=1)


# Guard I (card 13, experiments/LOG.md 2026-12-22; limit 1.25 kept fixed as the card-13 review asked). With dropout
# the reported training loss is measured with 20% of the neurons switched off, so this guard is easier to pass.
MAX_PREDICTION_TO_TRAINING_LOSS = 1.25


def test_training_rows_forecast_as_well_as_training_loss_says(nm, split, short_run):
    """Guard I: MSE on the training rows in prediction mode is at most 1.25 x the last reported training loss."""
    train, _ = split
    pred = nm.predict_network(short_run, train)
    z_true = (train["Umsatz"].to_numpy() - short_run.scaler.mean) / short_run.scaler.std
    z_pred = (pred["prediction"].to_numpy() - short_run.scaler.mean) / short_run.scaler.std
    prediction_mode_loss = float(np.mean((z_pred - z_true) ** 2))
    assert prediction_mode_loss <= MAX_PREDICTION_TO_TRAINING_LOSS * short_run.train_loss[-1]


# Check C (Kaggle file): the 3 validated networks (trained to 31.07.2017, stopped on the validation year), forecasts
# averaged over seeds 0-2 (decision 2026-12-22 for network cards); negative forecasts are reported, not clipped.
# Kaggle's test.csv is kept outside the repository (decision 2026-12-02).
N_KAGGLE_ROWS = 1830
SUBMISSION = CARD_FOLDER / "submission_card13c_network.csv"


@pytest.fixture(scope="module")
def template():
    from baseline import KAGGLE_TEMPLATE

    if not KAGGLE_TEMPLATE.exists():
        pytest.skip(f"Kaggle test.csv not found at {KAGGLE_TEMPLATE} (kept outside the repository)")
    return pd.read_csv(KAGGLE_TEMPLATE)


def test_kaggle_forecast_is_the_mean_over_networks(nm, short_run, template):
    """Check C: the Kaggle forecast is the mean of the networks' forecasts, one per template id, same order."""
    single = nm.kaggle_predictions_network([short_run], template)
    assert list(single.columns) == ["id", "umsatz"]
    assert list(single["id"]) == list(template["id"])
    rows = template.assign(Datum=pd.to_datetime(template["Datum"]))
    np.testing.assert_allclose(single["umsatz"], nm.predict_network(short_run, rows)["prediction"], atol=1e-6)
    shifted = type(short_run)(**{**vars(short_run), "scaler": nm.TargetScaler().fit([0.0, 200.0])})
    pair = nm.kaggle_predictions_network([short_run, shifted], template)
    expected = (single["umsatz"] + nm.kaggle_predictions_network([shifted], template)["umsatz"]) / 2
    np.testing.assert_allclose(pair["umsatz"], expected, atol=1e-6)


def test_kaggle_file_equals_template(template):
    """Check C: the written file has header id,umsatz, exactly Kaggle's ids, no missing values, all > 0."""
    assert SUBMISSION.exists(), "Kaggle file not written yet: run 3_Model/network_13c/mercy-regularisation.ipynb"
    sub = pd.read_csv(SUBMISSION)
    assert list(sub.columns) == ["id", "umsatz"]
    assert len(sub) == len(template) == N_KAGGLE_ROWS
    assert sub["id"].is_unique
    assert set(sub["id"]) == set(template["id"])
    assert sub["umsatz"].notna().all()
    assert (sub["umsatz"] > 0).all(), f"{(sub['umsatz'] <= 0).sum()} forecasts <= 0 (reported, not clipped)"


def test_runs_csv_has_one_row_per_seed():
    """runs.csv: one row per seed 0, 1, 2 of card 13c with all logged fields filled in."""
    assert RUNS_CSV.exists(), "runs.csv not written yet: run 3_Model/network_13c/mercy-regularisation.ipynb"
    runs = pd.read_csv(RUNS_CSV, dtype={"card": str})
    assert set(RUN_FIELDS) <= set(runs.columns)
    assert set(runs["card"]) == {"13c"}
    assert sorted(runs["seed"].tolist()) == SEEDS
    assert runs[RUN_FIELDS].notna().all().all()
    for _, run in runs.iterrows():
        config = json.loads(run["config"])
        assert config["layers"] == LAYERS and config["dropout"] == DROPOUT_RATE
        assert config["max_epochs"] == MAX_EPOCHS and config["patience"] == PATIENCE
        train_loss, val_loss = json.loads(run["train_loss"]), json.loads(run["val_loss"])
        assert len(train_loss) == len(val_loss) == run["stopped_epoch"] <= MAX_EPOCHS
        assert 1 <= run["best_epoch"] <= run["stopped_epoch"]
