"""Forex prediction model implementation."""

from ml_models.base_predictor import BasePredictor


class ForexPredictor(BasePredictor):
    ASSET_TYPE = "forex"
