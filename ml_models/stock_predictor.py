"""Stock prediction model implementation."""

from ml_models.base_predictor import BasePredictor


class StockPredictor(BasePredictor):
    ASSET_TYPE = "stock"
