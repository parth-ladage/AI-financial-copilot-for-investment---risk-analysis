"""Factory to select the correct predictor class by ticker type."""

from ml_models.crypto_predictor import CryptoPredictor
from ml_models.forex_predictor import ForexPredictor
from ml_models.stock_predictor import StockPredictor


def get_predictor_for_ticker(ticker: str):
    ticker = ticker.upper()
    if ticker.endswith("=X"):
        return ForexPredictor()
    if ticker.endswith("-USD") or ticker.endswith("-USDT"):
        return CryptoPredictor()
    return StockPredictor()
