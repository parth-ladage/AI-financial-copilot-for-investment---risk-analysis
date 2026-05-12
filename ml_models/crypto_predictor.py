"""Crypto prediction model implementation."""

from ml_models.base_predictor import BasePredictor


class CryptoPredictor(BasePredictor):
    ASSET_TYPE = "crypto"
