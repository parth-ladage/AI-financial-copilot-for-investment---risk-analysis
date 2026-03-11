"""
Stock Prediction Engine — XGBoost + sklearn pipeline.
"""

from __future__ import annotations

import os
import logging
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from backend.app.config import settings
from backend.app.pipelines.feature_engineering import compute_features

logger = logging.getLogger(__name__)


class StockPredictor:
    """XGBoost-based stock price predictor."""

    FEATURE_COLS = [
        "sma_20", "sma_50", "ema_12", "ema_26",
        "rsi_14", "macd", "macd_signal",
        "bollinger_upper", "bollinger_lower",
    ]

    def __init__(self):
        self.model: Pipeline | None = None
        self.model_dir = Path(settings.MODEL_DIR)
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def build_pipeline(self) -> Pipeline:
        """Create a fresh sklearn + XGBoost pipeline."""
        return Pipeline([
            ("scaler", StandardScaler()),
            ("xgb", XGBRegressor(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="reg:squarederror",
                random_state=42,
            )),
        ])

    def prepare_data(self, df: pd.DataFrame, horizon: int = 5):
        """Prepare features and target for training."""
        features = compute_features(df)

        # Target: future close price (shifted by horizon)
        features["target"] = df["Close"].shift(-horizon)

        # Drop rows with NaN
        features.dropna(inplace=True)

        X = features[self.FEATURE_COLS].values
        y = features["target"].values

        return X, y

    def train(self, ticker: str, df: pd.DataFrame, horizon: int = 5) -> dict:
        """Train the model on historical data."""
        X, y = self.prepare_data(df, horizon)

        # Train/test split (80/20, chronological)
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        self.model = self.build_pipeline()
        self.model.fit(X_train, y_train)

        # Evaluate
        from ml_models.evaluate import evaluate_predictions
        y_pred = self.model.predict(X_test)
        metrics = evaluate_predictions(y_test, y_pred)

        # Save
        self.save(ticker)

        logger.info(f"Trained model for {ticker}: {metrics}")
        return metrics

    def predict(self, ticker: str, horizon: int = 5) -> list[float]:
        """Predict future prices using the trained model."""
        import yfinance as yf

        if self.model is None:
            self.load(ticker)

        df = yf.download(ticker, period="6mo", progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        features = compute_features(df)
        features.dropna(inplace=True)

        if features.empty:
            return []

        # Use the last row of features to predict
        last_features = features[self.FEATURE_COLS].iloc[-1:].values
        pred = self.model.predict(last_features)

        # Generate a simple trajectory
        predictions = []
        current = float(pred[0])
        for i in range(horizon):
            predictions.append(round(current + np.random.normal(0, current * 0.005), 2))
        return predictions

    def save(self, ticker: str) -> None:
        """Persist model to disk."""
        path = self.model_dir / f"{ticker}_model.joblib"
        joblib.dump(self.model, path)
        logger.info(f"Model saved to {path}")

    def load(self, ticker: str) -> None:
        """Load model from disk."""
        path = self.model_dir / f"{ticker}_model.joblib"
        if not path.exists():
            raise FileNotFoundError(f"No model found at {path}")
        self.model = joblib.load(path)
        logger.info(f"Model loaded from {path}")
