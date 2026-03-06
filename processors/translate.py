"""
processors/translate.py
Dịch tiêu đề và tóm tắt bài viết sang tiếng Việt bằng deep-translator (Google).
Tiêu đề gốc (tiếng Anh) được giữ lại trong ngoặc bên cạnh.
"""

from deep_translator import GoogleTranslator
from concurrent.futures import ThreadPoolExecutor, as_completed


def _translate_text(text: str) -> str:
    """Translate a single text string to Vietnamese. Handles texts > 5000 chars by chunking."""
    if not text or not text.strip():
        return text
    try:
        # Google Translate limit is ~5000 chars per request
        if len(text) <= 4800:
            translated = GoogleTranslator(source="auto", target="vi").translate(text)
            return translated if translated else text
        else:
            # Split into chunks at sentence boundaries
            chunks = []
            current = ""
            for sentence in text.replace(". ", ".||||").split("||||"):
                if len(current) + len(sentence) < 4800:
                    current += sentence
                else:
                    chunks.append(current)
                    current = sentence
            if current:
                chunks.append(current)
            translated_chunks = [
                GoogleTranslator(source="auto", target="vi").translate(c) or c
                for c in chunks
            ]
            return " ".join(translated_chunks)
    except Exception:
        return text


def _translate_article(article: dict) -> dict:
    """Translate title and summary of a single article. Keeps original title in parentheses."""
    original_title = article.get("title", "")
    original_summary = article.get("summary", "")

    vi_title   = _translate_text(original_title)
    vi_summary = _translate_text(original_summary) if original_summary else ""

    # Format: Vietnamese title (English title)
    if vi_title and vi_title.lower() != original_title.lower():
        article["title"]   = f"{vi_title} ({original_title})"
    article["summary"] = vi_summary
    return article


def _translate_model_update(update: dict) -> dict:
    """Translate model update title. Keeps original in parentheses."""
    original = update.get("title", "")
    vi_title  = _translate_text(original)
    if vi_title and vi_title.lower() != original.lower():
        update["title"] = f"{vi_title} ({original})"
    return update


def translate_articles(articles: list) -> list:
    """
    Translate all article titles and summaries in parallel.
    Returns the same list with Vietnamese text.
    """
    if not articles:
        return articles

    print(f"  🌐 Đang dịch {len(articles)} bài sang tiếng Việt...")
    translated = [None] * len(articles)

    with ThreadPoolExecutor(max_workers=min(8, len(articles))) as executor:
        futures = {
            executor.submit(_translate_article, art): i
            for i, art in enumerate(articles)
        }
        for future in as_completed(futures):
            idx = futures[future]
            try:
                translated[idx] = future.result()
            except Exception:
                translated[idx] = articles[idx]

    print("  ✓ Dịch xong")
    return translated


def translate_model_updates(updates: list) -> list:
    """Translate model update titles in parallel."""
    if not updates:
        return updates

    print(f"  🌐 Đang dịch {len(updates)} model updates sang tiếng Việt...")
    translated = [None] * len(updates)

    with ThreadPoolExecutor(max_workers=min(8, len(updates))) as executor:
        futures = {
            executor.submit(_translate_model_update, u): i
            for i, u in enumerate(updates)
        }
        for future in as_completed(futures):
            idx = futures[future]
            try:
                translated[idx] = future.result()
            except Exception:
                translated[idx] = updates[idx]

    print("  ✓ Dịch xong")
    return translated
