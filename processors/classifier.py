"""
processors/classifier.py
Classify AI articles into 4 categories based on keyword matching.
Categories: model_release | research | business | regulation
"""

CATEGORY_RULES = {
    "model_release": [
        "release", "launch", "unveil", "introduce", "new model",
        "gpt-5", "gpt-4", "claude 3", "claude 4", "gemini 2", "llama 4",
        "update", "version", "upgrade", "out now", "available",
        "chatgpt", "copilot", "announced", "debut", "ship",
    ],
    "research": [
        "research", "paper", "study", "arxiv", "breakthrough",
        "scientists", "algorithm", "dataset", "benchmark",
        "university", "lab", "open source", "training", "architecture",
        "transformer", "diffusion", "reasoning", "multimodal",
    ],
    "business": [
        "funding", "investment", "billion", "million", "valuation",
        "acquire", "merger", "partnership", "deal", "startup",
        "revenue", "profit", "ipo", "venture", "ceo", "hire",
        "expand", "market", "enterprise", "customer",
    ],
    "regulation": [
        "regulation", "law", "policy", "ban", "congress", "senate",
        "government", "eu", "gdpr", "copyright", "safety", "risk",
        "ethics", "bias", "lawsuit", "court", "rule", "compliance",
        "restrict", "china", "act", "legislation",
    ],
}

PRIORITY = ["model_release", "research", "business", "regulation"]


def classify(articles: list[dict]) -> list[dict]:
    """
    Add 'category' field to each article.
    Default to 'business' if no category matched.
    """
    for article in articles:
        text = (article.get("title", "") + " " + article.get("summary", "")).lower()
        assigned = "business"  # default

        for cat in PRIORITY:
            if any(kw in text for kw in CATEGORY_RULES[cat]):
                assigned = cat
                break

        article["category"] = assigned

    # Count per category
    from collections import Counter
    counts = Counter(a["category"] for a in articles)
    print(f"  🏷️  Phân loại: {dict(counts)}")
    return articles
