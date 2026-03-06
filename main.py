"""
main.py — Morning Briefing Orchestrator
Chạy: python main.py
"""

import sys
import webbrowser
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# ── Storage ───────────────────────────────────────────────────
from storage.database import (
    init_db,
    save_articles,
    save_bank_rates,
    save_model_updates,
    save_sbv_rate,
    get_bank_rates_with_delta,
    get_sbv_rate,
)

# ── Collectors ────────────────────────────────────────────────
from collectors.ai_news   import fetch_ai_news
from collectors.ai_models import fetch_model_updates
from collectors.bank_rates import fetch_bank_rates, fetch_sbv_rate

# ── Processors ────────────────────────────────────────────────
from processors.dedup      import deduplicate
from processors.classifier import classify
from processors.validator  import validate_rates, validate_articles
from processors.translate  import translate_articles, translate_model_updates

# ── Reporter ──────────────────────────────────────────────────
from reporter.report import generate_report


def main():
    start = datetime.now()
    print("=" * 55)
    print("  🌅  MORNING BRIEFING SYSTEM")
    print(f"  {start.strftime('%A, %d/%m/%Y  %H:%M:%S')}")
    print("=" * 55)

    # Step 1: Init database
    init_db()

    today = start.strftime("%Y-%m-%d")

    # Step 2: Collect all data in parallel (news + models + bank + sbv)
    print("\n[1/4] Thu thập dữ liệu song song...")
    results = {}
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {
            executor.submit(fetch_ai_news):      "ai_news",
            executor.submit(fetch_model_updates): "models",
            executor.submit(fetch_bank_rates):    "bank",
            executor.submit(fetch_sbv_rate):      "sbv",
        }
        for future in as_completed(futures):
            key = futures[future]
            try:
                results[key] = future.result()
            except Exception as e:
                print(f"  ✗ Lỗi [{key}]: {e}")
                results[key] = [] if key != "sbv" else {}

    raw_articles   = results.get("ai_news",  [])
    model_updates  = results.get("models",   [])
    raw_rates      = results.get("bank",     [])
    sbv_data       = results.get("sbv",      {})

    # Step 3: Process articles
    print("\n[2/5] Xử lý và làm sạch dữ liệu...")
    articles = validate_articles(raw_articles)
    articles = deduplicate(articles)
    articles = classify(articles)

    # Step 3b: Translate to Vietnamese
    print("\n[3/5] Dịch sang tiếng Việt...")
    articles      = translate_articles(articles)
    model_updates = translate_model_updates(model_updates)

    rates = validate_rates(raw_rates)

    # Step 4: Save to database
    print("\n[4/5] Lưu vào database...")
    if articles:
        save_articles(articles, today)
    if rates:
        save_bank_rates(rates, today)
    if model_updates:
        save_model_updates(model_updates, today)
    if sbv_data:
        save_sbv_rate(sbv_data, today)

    # Reload rates with delta calculation
    rates_with_delta = get_bank_rates_with_delta(today)
    if not rates_with_delta:
        rates_with_delta = rates  # fallback if DB is fresh (first run)

    sbv_for_report = get_sbv_rate(today) or sbv_data

    # Step 5: Generate HTML report
    print("\n[5/5] Tạo báo cáo HTML...")
    report_path = generate_report(
        articles      = articles,
        rates         = rates_with_delta,
        model_updates = model_updates,
        sbv_rate      = sbv_for_report,
    )

    # Step 6: Open in browser
    elapsed = (datetime.now() - start).seconds
    print(f"\n⏱️  Hoàn thành trong {elapsed}s")
    print(f"📂 Báo cáo: {report_path}")
    print("=" * 55)

    try:
        webbrowser.open(f"file://{report_path}")
    except Exception:
        print("  (Không thể tự mở trình duyệt — mở file thủ công)")


if __name__ == "__main__":
    main()
