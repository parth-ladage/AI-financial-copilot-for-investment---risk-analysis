"""
Model evaluation metrics.
"""

from __future__ import annotations

import numpy as np


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute regression metrics."""
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    mae = float(np.mean(np.abs(y_true - y_pred)))
    mape = float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100) if np.all(y_true != 0) else 0.0

    # Directional accuracy: did we predict the direction of movement correctly?
    if len(y_true) > 1:
        actual_dir = np.sign(np.diff(y_true))
        pred_dir = np.sign(np.diff(y_pred))
        dir_accuracy = float(np.mean(actual_dir == pred_dir) * 100)
    else:
        dir_accuracy = 0.0

    return {
        "rmse": round(rmse, 4),
        "mae": round(mae, 4),
        "mape": round(mape, 2),
        "directional_accuracy": round(dir_accuracy, 2),
    }
