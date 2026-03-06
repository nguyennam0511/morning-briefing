"""
processors/dedup.py
Remove duplicate articles based on URL and title similarity.
Also filters out articles already seen in the last DEDUP_DAYS.
"""

import re
from config import DEDUP_DAYS
from storage.database import get_recent_urls


def _normalize_title(title: str) -> str:
    """Lowercase, remove punctuation, collapse spaces."""
    t = title.lower()
    t = re.sub(r"[^\w\s]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _title_similarity(a: str, b: str) -> float:
    """Simple word-overlap similarity between two normalized titles."""
    words_a = set(_normalize_title(a).split())
    words_b = set(_normalize_title(b).split())
    if not words_a or not words_b:
        return 0.0
    intersection = words_a & words_b
    union = words_a | words_b
    return len(intersection) / len(union)


def deduplicate(articles: list[dict], similarity_threshold: float = 0.75) -> list[dict]:
    """
    1. Remove articles whose URL was already saved in the last DEDUP_DAYS.
    2. Remove articles with very similar titles within the current batch.
    Returns deduplicated list.
    """
    # Step 1: Filter against DB history
    try:
        seen_urls = get_recent_urls(DEDUP_DAYS)
    except Exception:
        seen_urls = set()

    fresh = [a for a in articles if a.get("url") not in seen_urls]

    # Step 2: Intra-batch dedup by title similarity
    # Prefer articles from more reputable sources (keep first occurrence)
    unique = []
    for article in fresh:
        is_dup = False
        for kept in unique:
            sim = _title_similarity(article.get("title", ""), kept.get("title", ""))
            if sim >= similarity_threshold:
                is_dup = True
                break
        if not is_dup:
            unique.append(article)

    print(f"  🔁 Dedup: {len(articles)} → {len(unique)} bài (loại {len(articles) - len(unique)})")
    return unique
