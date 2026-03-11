"""
FinBERT-based financial sentiment analyzer.
Uses the ProsusAI/finbert model from HuggingFace.
"""

from __future__ import annotations

import logging
from functools import lru_cache

logger = logging.getLogger(__name__)

# Lazy-loaded pipeline
_pipeline = None


def _get_pipeline():
    """Lazy-load the FinBERT sentiment pipeline."""
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline as hf_pipeline
        logger.info("Loading FinBERT model (ProsusAI/finbert)...")
        _pipeline = hf_pipeline(
            "sentiment-analysis",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert",
            top_k=1,
            truncation=True,
            max_length=512,
        )
        logger.info("FinBERT model loaded successfully")
    return _pipeline


class FinBERTAnalyzer:
    """Analyze financial text sentiment using FinBERT."""

    def analyze(self, texts: list[str]) -> list[dict]:
        """
        Run sentiment analysis on a list of texts.

        Returns:
            list of {"label": "positive"|"negative"|"neutral", "score": float}
        """
        if not texts:
            return []

        try:
            pipe = _get_pipeline()
            results = pipe(texts, batch_size=16)

            output = []
            for result in results:
                if isinstance(result, list):
                    result = result[0]
                output.append({
                    "label": result["label"].lower(),
                    "score": round(result["score"], 4),
                })
            return output

        except Exception as e:
            logger.error(f"FinBERT analysis failed: {e}")
            return [{"label": "neutral", "score": 0.0} for _ in texts]

    def analyze_single(self, text: str) -> dict:
        """Analyze a single text and return sentiment."""
        results = self.analyze([text])
        return results[0] if results else {"label": "neutral", "score": 0.0}
