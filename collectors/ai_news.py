"""
collectors/ai_news.py
Fetch AI news from RSS feeds in parallel.
Returns a list of article dicts (before dedup / classify).
"""

import feedparser
import requests
import time
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import AI_FEEDS, HOURS_LOOKBACK, MAX_PER_FEED, REQUEST_TIMEOUT, REQUEST_HEADERS


def _parse_feed(feed_cfg: dict) -> list[dict]:
    """Fetch and parse a single RSS feed. Returns [] on error."""
    name = feed_cfg["name"]
    url  = feed_cfg["url"]
    articles = []

    try:
        resp = requests.get(url, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)

        count = 0
        for entry in feed.entries:
            if count >= MAX_PER_FEED:
                break

            # Parse published date
            pub_struct = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
            if pub_struct:
                pub_dt = datetime(*pub_struct[:6], tzinfo=timezone.utc)
                if pub_dt < cutoff:
                    continue  # Too old
                pub_str = pub_dt.strftime("%Y-%m-%d %H:%M")
            else:
                pub_str = ""

            title   = getattr(entry, "title", "").strip()
            link    = getattr(entry, "link", "").strip()
            summary = getattr(entry, "summary", "") or getattr(entry, "description", "")
            # Strip HTML tags from summary
            summary = _strip_html(summary)[:800]

            if not title or not link:
                continue

            articles.append({
                "title":     title,
                "source":    name,
                "url":       link,
                "summary":   summary,
                "published": pub_str,
                "category":  None,  # filled by classifier
            })
            count += 1

        print(f"  ✓ {name}: {len(articles)} bài")
    except Exception as e:
        print(f"  ✗ {name}: {e}")

    return articles


def _strip_html(text: str) -> str:
    """Remove HTML tags from a string."""
    import re
    clean = re.compile(r"<[^>]+>")
    return clean.sub(" ", text).strip()


def fetch_ai_news() -> list[dict]:
    """
    Fetch all feeds in parallel. Returns merged, undeduped article list.
    """
    print("📰 Đang thu thập tin tức AI...")
    all_articles = []

    with ThreadPoolExecutor(max_workers=len(AI_FEEDS)) as executor:
        futures = {executor.submit(_parse_feed, cfg): cfg for cfg in AI_FEEDS}
        for future in as_completed(futures):
            result = future.result()
            all_articles.extend(result)

    print(f"  → Tổng: {len(all_articles)} bài (trước dedup)")
    return all_articles
