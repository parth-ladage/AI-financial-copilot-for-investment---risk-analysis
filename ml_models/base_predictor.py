"""
Common prediction pipeline logic for stocks, crypto, and forex.
"""

from __future__ import annotations

import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from backend.app.config import settings
from backend.app.pipelines.feature_engineering import compute_features

logger = logging.getLogger(__name__)


class BasePredictor:
    """Shared predictor base class for all asset classes."""

    FEATURE_COLS = [
        "sma_20", "sma_50", "ema_12", "ema_26",
        "rsi_14", "macd", "macd_signal",
        "bollinger_upper", "bollinger_lower",
    ]

    ASSET_TYPE = "generic"

    def __init__(self):
        self.model = None
        self.last_price = 0.0
        self.model_dir = Path(settings.MODEL_DIR)
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def build_pipeline(self) -> Pipeline:
        return Pipeline([
            ("scaler", StandardScaler()),
            ("xgb", XGBRegressor(
                n_estimators=150,
                max_depth=5,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="reg:squarederror",
                random_state=42,
                verbosity=0,
            )),
        ])

    def prepare_data(self, df: pd.DataFrame, horizon: int = 5):
        features = compute_features(df)
        features["target"] = df["Close"].shift(-horizon)
        features.dropna(inplace=True)

        return features[self.FEATURE_COLS].values, features["target"].values

    def train(self, ticker: str, df: pd.DataFrame, horizon: int = 5) -> dict:
        X, y = self.prepare_data(df, horizon)
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        self.model = self.build_pipeline()
        self.model.fit(X_train, y_train)

        from ml_models.evaluate import evaluate_predictions
        y_pred = self.model.predict(X_test)
        metrics = evaluate_predictions(y_test, y_pred)

        self.save(ticker)
        logger.info(f"Trained {self.ASSET_TYPE} model for {ticker}: {metrics}")
        return metrics

    def predict(self, ticker: str, db_df: pd.DataFrame, horizon: int = 5) -> list[dict]:
        if db_df.empty:
            return []

        if self.model is None:
            try:
                self.load(ticker)
            except FileNotFoundError:
                logger.warning(f"No trained model for {ticker}, returning baseline forecast")
                return self._baseline_forecast(db_df, horizon)

        features_df = compute_features(db_df)
        features_df.dropna(inplace=True)
        if features_df.empty:
            return self._baseline_forecast(db_df, horizon)

        last_price = float(db_df["Close"].iloc[-1])
        self.last_price = last_price
        last_features = features_df[self.FEATURE_COLS].iloc[-1:].values
        current_features = last_features.copy()
        current_price = last_price
        start_date = pd.to_datetime(db_df.index[-1]).date()

        predictions = []
        for day in range(1, horizon + 1):
            try:
                predicted_price = float(self.model.predict(current_features)[0])
                max_move = current_price * 0.10
                predicted_price = np.clip(predicted_price, current_price - max_move, current_price + max_move)

                predictions.append({
                    "date": (start_date + pd.Timedelta(days=day)).isoformat(),
                    "day": day,
                    "price": round(predicted_price, 2),
                })

                pct_change = (predicted_price - last_price) / last_price if last_price else 0
                current_features[0] *= (1 + pct_change * 0.5)
                current_price = predicted_price
            except Exception as e:
                logger.error(f"Prediction failed for {ticker} day {day}: {e}")
                break

        return predictions if predictions else self._baseline_forecast(db_df, horizon)

    def _baseline_forecast(self, db_df: pd.DataFrame, horizon: int) -> list[dict]:
        last_price = float(db_df["Close"].iloc[-1])
        if not isinstance(db_df.index, pd.DatetimeIndex):
            db_df = db_df.copy()
            db_df.index = pd.DatetimeIndex(db_df.index)

        start_date = pd.to_datetime(db_df.index[-1]).date()
        returns = db_df["Close"].pct_change().dropna()
        volatility = float(returns.std()) if len(returns) > 1 else 0.02

        predictions = []
        current = last_price
        for day in range(1, horizon + 1):
            change = np.random.normal(0, volatility * current)
            current = current + change
            predictions.append({
                "date": (start_date + pd.Timedelta(days=day)).isoformat(),
                "day": day,
                "price": round(current, 2),
            })

        return predictions

    def _model_path(self, ticker: str) -> Path:
        return self.model_dir / f"{ticker}_model.joblib"

    def save(self, ticker: str) -> None:
        path = self._model_path(ticker)
        joblib.dump(self.model, path)
        logger.info(f"Model saved to {path}")

    def load(self, ticker: str) -> None:
        path = self._model_path(ticker)
        if not path.exists():
            raise FileNotFoundError(f"No model found at {path}")
        self.model = joblib.load(path)
        logger.info(f"Model loaded from {path}")
