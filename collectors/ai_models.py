"""
collectors/ai_models.py
Track specific AI model release/update news within the last MODEL_DAYS_LOOKBACK days.
"""

import feedparser
import requests
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import AI_MODELS, MODEL_DAYS_LOOKBACK, REQUEST_TIMEOUT, REQUEST_HEADERS


def _fetch_model_updates(model_cfg: dict) -> list[dict]:
    """Check a model's RSS feed for recent keyword-matching updates."""
    model_name = model_cfg["name"]
    keywords   = [kw.lower() for kw in model_cfg.get("keywords", [])]
    feed_url   = model_cfg.get("feed_url", "")
    updates    = []

    if not feed_url:
        return updates

    try:
        resp = requests.get(feed_url, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        cutoff = datetime.now(timezone.utc) - timedelta(days=MODEL_DAYS_LOOKBACK)

        for entry in feed.entries:
            title = getattr(entry, "title", "").strip().lower()
            link  = getattr(entry, "link", "").strip()

            # Check if any keyword appears in the title or summary
            summary = getattr(entry, "summary", "") or ""
            content = (title + " " + summary).lower()

            if not any(kw in content for kw in keywords):
                continue

            pub_struct = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
            if pub_struct:
                pub_dt = datetime(*pub_struct[:6], tzinfo=timezone.utc)
                if pub_dt < cutoff:
                    continue
                pub_str = pub_dt.strftime("%Y-%m-%d")
            else:
                pub_str = datetime.now().strftime("%Y-%m-%d")

            updates.append({
                "model":     model_name,
                "title":     getattr(entry, "title", "").strip(),
                "url":       link,
                "published": pub_str,
            })

        if updates:
            print(f"  🤖 {model_name}: {len(updates)} update(s)")
        else:
            print(f"  🤖 {model_name}: không có update mới")

    except Exception as e:
        print(f"  ✗ Model tracker [{model_name}]: {e}")

    return updates


def fetch_model_updates() -> list[dict]:
    """
    Fetch model update news for all tracked AI models in parallel.
    Returns list of update dicts.
    """
    print("🤖 Đang theo dõi AI Model updates...")
    all_updates = []

    with ThreadPoolExecutor(max_workers=len(AI_MODELS)) as executor:
        futures = [executor.submit(_fetch_model_updates, m) for m in AI_MODELS]
        for future in futures:
            all_updates.extend(future.result())

    # Sort by published date desc
    all_updates.sort(key=lambda x: x.get("published", ""), reverse=True)
    print(f"  → Tổng model updates: {len(all_updates)}")
    return all_updates
