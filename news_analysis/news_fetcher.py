"""
News fetcher — pulls financial headlines from RSS feeds.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import feedparser

logger = logging.getLogger(__name__)

# RSS feed URLs for financial news
RSS_FEEDS = {
    "yahoo_finance": "https://finance.yahoo.com/news/rssindex",
    "marketwatch": "https://feeds.marketwatch.com/marketwatch/topstories/",
    "reuters_business": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx6TVdZU0FtVnVHZ0pWVXlnQVAB",
}


def fetch_news(ticker: str, max_articles: int = 20) -> list[dict[str, Any]]:
    """
    Fetch financial news articles related to a ticker.

    Returns:
        list of {"title": str, "source": str, "link": str, "published": datetime | None}
    """
    articles: list[dict[str, Any]] = []

    # Method 1: Yahoo Finance RSS
    try:
        yahoo_url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US"
        feed = feedparser.parse(yahoo_url)
        for entry in feed.entries[:max_articles]:
            articles.append({
                "title": entry.get("title", ""),
                "source": "Yahoo Finance",
                "link": entry.get("link", ""),
                "published": _parse_date(entry.get("published")),
            })
    except Exception as e:
        logger.warning(f"Yahoo Finance RSS failed for {ticker}: {e}")

    # Method 2: General financial feeds (filter by ticker mention)
    for feed_name, feed_url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries:
                title = entry.get("title", "")
                if ticker.upper() in title.upper() or _company_in_title(ticker, title):
                    articles.append({
                        "title": title,
                        "source": feed_name.replace("_", " ").title(),
                        "link": entry.get("link", ""),
                        "published": _parse_date(entry.get("published")),
                    })
        except Exception as e:
            logger.warning(f"RSS feed {feed_name} failed: {e}")

    # Deduplicate by title
    seen = set()
    unique = []
    for article in articles:
        if article["title"] not in seen:
            seen.add(article["title"])
            unique.append(article)

    return unique[:max_articles]


def _company_in_title(ticker: str, title: str) -> bool:
    """Check if the company name associated with a ticker appears in the title."""
    company_map = {
        "AAPL": "Apple",
        "GOOGL": "Google",
        "GOOG": "Google",
        "MSFT": "Microsoft",
        "AMZN": "Amazon",
        "TSLA": "Tesla",
        "META": "Meta",
        "NVDA": "Nvidia",
        "JPM": "JPMorgan",
        "V": "Visa",
        "JNJ": "Johnson",
    }
    company = company_map.get(ticker.upper(), "")
    return company.lower() in title.lower() if company else False


def _parse_date(date_str: str | None) -> datetime | None:
    """Try to parse a date string from an RSS feed."""
    if not date_str:
        return None
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(date_str)
    except Exception:
        return None
