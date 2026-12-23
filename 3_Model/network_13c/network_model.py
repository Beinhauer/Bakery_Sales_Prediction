"""Experiment card 13c (Mercy): the card-13d network with dropout 0.2 after each hidden layer.

Card: issues/023-card13c-network-regularisation-mercy.md (decision 2026-12-23). Tested by
checks/test_card13c_mercy_network.py. Copy of 3_Model/network_13d/network_model.py (card 13d) with one change: a
Dropout(0.2) layer after each of the two hidden layers. In each training step dropout switches off a random 20% of
the neurons of that layer; when forecasting all neurons are used (Keras does this automatically).

Same inputs and rows as card 3 (weekday x group, month x group, holidays x group; built with
`design_matrix_hol` from 3_Model/holiday_model.py, reused, not edited), with a small feed-forward network
instead of linear regression:

    input (117) -> Dense(16, relu) -> Dropout(0.2) -> Dense(16, relu) -> Dropout(0.2) -> Dense(1)

Loss MSE, Adam (learning rate 0.001), batch size 32, at most 300 epochs, early stopping on the validation
loss (patience 20, best weights restored). The target `Umsatz` is standardised with the mean and standard
deviation of the training rows only; forecasts are converted back to € before any MAPE.

Known bias (card, decision 2026-12-15): early stopping watches the validation year, the same rows that
decide the card, so the result is slightly optimistic. In addition, the card-13 diagnosis already trained this
network once on the validation year (seed 0, 12 epochs).
"""

import json
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for folder in ("0_DataPreparation", "2_BaselineModel", "3_Model"):
    if str(ROOT / folder) not in sys.path:
        sys.path.insert(0, str(ROOT / folder))

from baseline import VAL_END, _add_keys, validation_metrics  # noqa: E402
from holiday_model import design_matrix_hol  # noqa: E402

import keras  # noqa: E402

UNITS = 16
DROPOUT_RATE = 0.2
LEARNING_RATE = 0.001
BATCH_SIZE = 32
MAX_EPOCHS = 300
PATIENCE = 20
CONFIG = {
    "inputs": "card 3 (117)",
    "layers": "Dense16relu-Dropout0.2-Dense16relu-Dropout0.2-Dense1",
    "dropout": DROPOUT_RATE,
    "loss": "mse",
    "optimizer": "adam",
    "learning_rate": LEARNING_RATE,
    "batch_size": BATCH_SIZE,
    "max_epochs": MAX_EPOCHS,
    "patience": PATIENCE,
    "target": "standardised with training mean and std",
}
RUNS_CSV = Path(__file__).resolve().parent / "runs.csv"


def network_inputs(rows):
    """Return the 117 card-3 inputs for `rows` as float numbers (same names and order as card 3)."""
    return design_matrix_hol(rows).astype("float32")


class TargetScaler:
    """Standardise sales with the mean and standard deviation of the rows it was fitted on (training only)."""

    def fit(self, y):
        y = np.asarray(y, dtype=float)
        self.mean, self.std = float(y.mean()), float(y.std())
        return self

    def transform(self, y):
        return (np.asarray(y, dtype=float) - self.mean) / self.std

    def inverse(self, z):
        return np.asarray(z, dtype=float) * self.std + self.mean


def build_network(n_inputs):
    """Return the compiled network of the card (fixed architecture, MSE loss, Adam)."""
    model = keras.Sequential(
        [
            keras.Input(shape=(n_inputs,)),
            keras.layers.Dense(UNITS, activation="relu"),
            keras.layers.Dropout(DROPOUT_RATE),
            keras.layers.Dense(UNITS, activation="relu"),
            keras.layers.Dropout(DROPOUT_RATE),
            keras.layers.Dense(1),
        ]
    )
    model.compile(loss="mse", optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE))
    return model


def early_stopping():
    """Stop when the validation loss has not improved for 20 epochs; keep the weights of the best epoch."""
    return keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE, restore_best_weights=True)


@dataclass
class NetworkRun:
    model: keras.Model
    scaler: TargetScaler
    columns: list
    seed: int
    train_loss: list
    val_loss: list
    stopped_epoch: int
    best_epoch: int
    runtime_s: float


def _refuse_kaggle_year(rows, name):
    if (rows["Datum"] > VAL_END).any():
        raise ValueError(f"{name} contains rows after {VAL_END.date()} (Kaggle year): not touched (check F)")


def train_network(train, val, seed, epochs=MAX_EPOCHS):
    """Train the card-13c network on `train`, early stopping on `val`; return a NetworkRun.

    The seed sets Python, NumPy and TensorFlow at once. Rows after 31.07.2018 are refused (check F).
    """
    _refuse_kaggle_year(train, "train")
    _refuse_kaggle_year(val, "val")
    keras.utils.set_random_seed(seed)
    X_train, X_val = network_inputs(train), network_inputs(val)
    scaler = TargetScaler().fit(train["Umsatz"])
    model = build_network(X_train.shape[1])
    start = time.perf_counter()
    history = model.fit(
        X_train.to_numpy(),
        scaler.transform(train["Umsatz"]),
        validation_data=(X_val.to_numpy(), scaler.transform(val["Umsatz"])),
        epochs=epochs,
        batch_size=BATCH_SIZE,
        callbacks=[early_stopping()],
        verbose=0,
    )
    val_loss = [float(v) for v in history.history["val_loss"]]
    return NetworkRun(
        model=model,
        scaler=scaler,
        columns=list(X_train.columns),
        seed=seed,
        train_loss=[float(v) for v in history.history["loss"]],
        val_loss=val_loss,
        stopped_epoch=len(val_loss),
        best_epoch=int(np.argmin(val_loss)) + 1,
        runtime_s=time.perf_counter() - start,
    )


def predict_network(run, rows):
    """Return `rows` with `weekday`, `month` and `prediction` in € (rows keep their order); never reads `Umsatz`."""
    out = _add_keys(rows)
    X = network_inputs(rows)[run.columns].to_numpy()
    out["prediction"] = run.scaler.inverse(run.model.predict(X, batch_size=1024, verbose=0).ravel())
    return out


def network_metrics(pred):
    """Return (MAPE per product group, MAPE per segment); refuses rows outside the validation year (check F)."""
    return validation_metrics(pred)


def kaggle_predictions_network(runs, template):
    """Return the Kaggle file (`id,umsatz`) for the rows of `template`: the mean forecast of the trained `runs`.

    As for card 13: the 3 validated networks as evaluated (trained to 31.07.2017, stopped on the validation
    year; decision 2026-12-22). Inputs come from the calendar only. Negative forecasts are kept, not clipped.
    """
    rows = template.assign(Datum=pd.to_datetime(template["Datum"]))
    forecasts = np.mean([predict_network(run, rows)["prediction"].to_numpy() for run in runs], axis=0)
    return pd.DataFrame({"id": rows["id"].to_numpy(), "umsatz": forecasts})


def _commit():
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def log_run(run, pred, card="13c", config=CONFIG, path=RUNS_CSV):
    """Append one row for `run` to runs.csv (replacing an earlier row of the same card and seed)."""
    ape = 100 * (pred["Umsatz"] - pred["prediction"]).abs() / pred["Umsatz"]
    row = {
        "date": date.today().isoformat(),
        "card": card,
        "commit": _commit(),
        "config": json.dumps(config),
        "seed": run.seed,
        "train_loss": json.dumps([round(v, 6) for v in run.train_loss]),
        "val_loss": json.dumps([round(v, 6) for v in run.val_loss]),
        "stopped_epoch": run.stopped_epoch,
        "best_epoch": run.best_epoch,
        "mape_overall": round(ape.mean(), 4),
        **{f"mape_{g}": round(ape[pred["Warengruppe"] == g].mean(), 4) for g in range(1, 7)},
        "runtime_s": round(run.runtime_s, 1),
    }
    runs = pd.read_csv(path, dtype={"card": str}) if path.exists() else pd.DataFrame(columns=list(row))
    runs = runs[~((runs["card"] == card) & (runs["seed"] == run.seed))]
    pd.concat([runs, pd.DataFrame([row])], ignore_index=True).to_csv(path, index=False)
    return row
