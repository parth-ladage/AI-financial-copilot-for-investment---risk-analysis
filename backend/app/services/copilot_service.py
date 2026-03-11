"""
RAG-based Financial Copilot service.
Uses FAISS vector store + sentence-transformers for retrieval.
"""

from __future__ import annotations

import logging
import os

import numpy as np
from backend.app.config import settings
from backend.app.models.schemas import CopilotResponseOut

logger = logging.getLogger(__name__)

# Lazy-loaded globals
_index = None
_embedder = None
_documents: list[str] = []


def _get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


def _get_index():
    """Load or create the FAISS index."""
    global _index, _documents
    if _index is not None:
        return _index

    import faiss
    index_path = os.path.join(settings.MODEL_DIR, "copilot_faiss.index")
    docs_path = os.path.join(settings.MODEL_DIR, "copilot_docs.npy")

    if os.path.exists(index_path) and os.path.exists(docs_path):
        _index = faiss.read_index(index_path)
        _documents = list(np.load(docs_path, allow_pickle=True))
    else:
        # Seed with default financial knowledge chunks
        _documents = _seed_documents()
        embedder = _get_embedder()
        embeddings = embedder.encode(_documents, show_progress_bar=False)
        dim = embeddings.shape[1]
        _index = faiss.IndexFlatL2(dim)
        _index.add(embeddings.astype("float32"))

        os.makedirs(settings.MODEL_DIR, exist_ok=True)
        faiss.write_index(_index, index_path)
        np.save(docs_path, np.array(_documents, dtype=object))

    return _index


def _seed_documents() -> list[str]:
    """Provide baseline financial knowledge chunks."""
    return [
        "Value at Risk (VaR) measures the maximum expected loss over a given time period at a certain confidence level. Historical VaR uses actual historical returns, while parametric VaR assumes a normal distribution.",
        "The Sharpe Ratio is calculated as (portfolio return - risk-free rate) / portfolio standard deviation. A higher Sharpe ratio indicates better risk-adjusted performance. Values above 1.0 are generally considered good.",
        "Monte Carlo simulation generates thousands of random price paths using geometric Brownian motion to estimate the probability distribution of future prices.",
        "Moving averages (SMA, EMA) help identify trends. When the short-term MA crosses above the long-term MA, it is a bullish signal (golden cross). The opposite is a bearish signal (death cross).",
        "RSI (Relative Strength Index) ranges from 0-100. Values above 70 suggest a stock is overbought, while values below 30 suggest it is oversold.",
        "MACD (Moving Average Convergence Divergence) is calculated as the 12-period EMA minus the 26-period EMA. The signal line is the 9-period EMA of the MACD. A bullish crossover occurs when MACD crosses above the signal line.",
        "Bollinger Bands consist of a middle band (SMA-20) and upper/lower bands at 2 standard deviations. Price touching the upper band may indicate overbought conditions, while touching the lower band may indicate oversold conditions.",
        "Beta measures a stock's volatility relative to the market. A beta of 1 means the stock moves with the market. Beta > 1 indicates higher volatility, beta < 1 indicates lower volatility.",
        "Maximum drawdown measures the largest peak-to-trough decline in portfolio value. It helps assess the worst-case scenario for an investment.",
        "Sentiment analysis using NLP models like FinBERT can process financial news and earnings reports to gauge market sentiment. Positive sentiment often correlates with upward price movements.",
        "Diversification reduces portfolio risk by combining assets with low correlation. Modern Portfolio Theory (MPT) suggests an optimal frontier where maximum return is achieved for a given risk level.",
        "P/E ratio (Price to Earnings) compares a company's stock price to its earnings per share. A high P/E may indicate overvaluation or high growth expectations.",
    ]


class CopilotService:
    """Retrieval-Augmented Generation financial assistant."""

    async def answer(self, query: str, ticker: str | None = None) -> CopilotResponseOut:
        """Retrieve relevant context from FAISS and synthesise an answer."""
        try:
            embedder = _get_embedder()
            index = _get_index()

            # Embed the query
            q_embedding = embedder.encode([query]).astype("float32")

            # Retrieve top-k
            k = min(3, len(_documents))
            distances, indices = index.search(q_embedding, k)

            sources = [_documents[i] for i in indices[0] if i < len(_documents)]

            # Build synthesised answer
            context = "\n\n".join(sources)
            answer = self._synthesize(query, context, ticker)

            return CopilotResponseOut(
                answer=answer,
                sources=sources,
                confidence=round(1.0 / (1.0 + float(distances[0][0])), 4),
            )

        except Exception as e:
            logger.error(f"Copilot error: {e}")
            return CopilotResponseOut(
                answer="I'm sorry, I couldn't process your query. Please try again.",
                sources=[],
                confidence=0.0,
            )

    def _synthesize(self, query: str, context: str, ticker: str | None) -> str:
        """Build a structured answer from retrieved context."""
        ticker_info = f" regarding {ticker}" if ticker else ""
        answer = f"Based on financial analysis{ticker_info}, here's what I found:\n\n"
        answer += context
        answer += "\n\nNote: This analysis is AI-generated. Always consult a financial advisor before making investment decisions."
        return answer
