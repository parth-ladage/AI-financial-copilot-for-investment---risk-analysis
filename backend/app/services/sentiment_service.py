"""
Sentiment analysis service — fetches news and runs FinBERT.
"""

from __future__ import annotations

import logging
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.stock import SentimentRecord
from backend.app.models.schemas import SentimentSummaryOut, SentimentOut
from news_analysis.news_fetcher import fetch_news
from news_analysis.finbert_analyzer import FinBERTAnalyzer

logger = logging.getLogger(__name__)


class SentimentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_ticker(self, ticker: str) -> SentimentSummaryOut:
        """Fetch headlines, run FinBERT, persist results, return summary."""
        articles = fetch_news(ticker)
        if not articles:
            return SentimentSummaryOut(
                ticker=ticker, avg_score=0, positive_pct=0,
                negative_pct=0, neutral_pct=0, total_articles=0,
            )

        analyzer = FinBERTAnalyzer()
        headlines = [a["title"] for a in articles]
        sentiments = analyzer.analyze(headlines)

        results: list[SentimentOut] = []
        for article, sent in zip(articles, sentiments):
            record = SentimentRecord(
                ticker=ticker,
                headline=article["title"][:500],
                source=article.get("source", ""),
                sentiment_label=sent["label"],
                sentiment_score=sent["score"],
                published_at=article.get("published"),
            )
            self.db.add(record)
            results.append(SentimentOut(
                headline=article["title"],
                source=article.get("source"),
                sentiment_label=sent["label"],
                sentiment_score=sent["score"],
                published_at=article.get("published"),
            ))

        await self.db.flush()

        # Aggregate stats
        total = len(results)
        pos = sum(1 for r in results if r.sentiment_label == "positive")
        neg = sum(1 for r in results if r.sentiment_label == "negative")
        neu = total - pos - neg
        avg = sum(r.sentiment_score for r in results) / total if total else 0

        return SentimentSummaryOut(
            ticker=ticker,
            avg_score=round(avg, 4),
            positive_pct=round(pos / total * 100, 1) if total else 0,
            negative_pct=round(neg / total * 100, 1) if total else 0,
            neutral_pct=round(neu / total * 100, 1) if total else 0,
            total_articles=total,
            articles=results,
        )
