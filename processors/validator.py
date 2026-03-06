"""
processors/validator.py
Data quality checks for bank rates and articles.
"""

from config import RATE_MIN_VALID, RATE_MAX_VALID


def validate_rates(rates: list[dict]) -> list[dict]:
    """
    Flag suspicious rates (out of valid range).
    Returns only valid rates with a 'flagged' key added.
    """
    valid = []
    for r in rates:
        rate_online  = r.get("rate_online")
        rate_counter = r.get("rate_counter")

        # At least one rate must be present
        if rate_online is None and rate_counter is None:
            continue

        flagged = False
        for val in [rate_online, rate_counter]:
            if val is not None and not (RATE_MIN_VALID <= val <= RATE_MAX_VALID):
                flagged = True
                break

        r["flagged"] = flagged
        valid.append(r)

    flagged_count = sum(1 for r in valid if r.get("flagged"))
    if flagged_count:
        print(f"  ⚠️  Validator: {flagged_count} mức lãi suất bất thường (đã giữ nhưng đánh dấu)")

    return valid


def validate_articles(articles: list[dict]) -> list[dict]:
    """
    Remove articles missing required fields.
    Returns clean list.
    """
    before = len(articles)
    clean = [
        a for a in articles
        if a.get("title") and a.get("url")
    ]
    removed = before - len(clean)
    if removed:
        print(f"  ⚠️  Validator: loại {removed} bài thiếu tiêu đề/link")
    return clean
