"""
collectors/bank_rates.py
Scrape lãi suất ngân hàng từ laisuatnganhang.vn và lãi suất điều hành từ SBV.
"""

import requests
from typing import Optional
from bs4 import BeautifulSoup
from config import (
    BANK_RATE_URL, SBV_URL, BANKS_TO_TRACK,
    REQUEST_TIMEOUT, REQUEST_HEADERS,
    RATE_MIN_VALID, RATE_MAX_VALID
)


def _parse_rate(text: str) -> Optional[float]:
    """Convert '5,8%' or '5.8' to float 5.8, return None if invalid."""
    try:
        cleaned = text.strip().replace(",", ".").replace("%", "").replace(" ", "")
        val = float(cleaned)
        if RATE_MIN_VALID <= val <= RATE_MAX_VALID:
            return val
        return None
    except (ValueError, AttributeError):
        return None


def fetch_bank_rates() -> list[dict]:
    """
    Scrape bank interest rates from laisuatnganhang.vn.
    Returns list of dicts: {bank, term, rate_online, rate_counter}
    """
    print("🏦 Đang thu thập lãi suất ngân hàng...")
    rates = []

    try:
        resp = requests.get(BANK_RATE_URL, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "lxml")

        # The site has tables with bank rate data
        tables = soup.find_all("table")
        if not tables:
            tables = soup.find_all("div", class_=lambda c: c and "table" in c.lower())

        for table in tables:
            rows = table.find_all("tr")
            headers = []

            for i, row in enumerate(rows):
                cells = row.find_all(["th", "td"])
                cell_texts = [c.get_text(strip=True) for c in cells]

                if i == 0:
                    headers = cell_texts
                    continue

                if not cell_texts or len(cell_texts) < 2:
                    continue

                # First column might be bank name or term
                bank_name = cell_texts[0] if cell_texts else ""

                # Check if this row contains any tracked bank
                matched_bank = next(
                    (b for b in BANKS_TO_TRACK if b.lower() in bank_name.lower()),
                    None
                )
                if not matched_bank:
                    continue

                # Try to extract term and rate from remaining cells
                for j, header in enumerate(headers[1:], start=1):
                    if j >= len(cell_texts):
                        break
                    rate = _parse_rate(cell_texts[j])
                    if rate is not None:
                        rates.append({
                            "bank": matched_bank,
                            "term": header,
                            "rate_online": rate,
                            "rate_counter": None,
                        })

        if rates:
            print(f"  → Thu thập được {len(rates)} mức lãi suất")
        else:
            print("  ⚠️  Không parse được bảng — dùng dữ liệu mẫu")
            rates = _fallback_sample_rates()

    except Exception as e:
        print(f"  ✗ Lỗi scrape lãi suất: {e}")
        rates = _fallback_sample_rates()

    return rates


def fetch_sbv_rate() -> dict:
    """
    Fetch SBV policy rates. Returns dict with refinancing_rate, rediscount_rate.
    Falls back to last known values if unavailable.
    """
    print("🏛️  Đang thu thập lãi suất SBV...")
    result = {
        "refinancing_rate": None,
        "rediscount_rate": None,
        "note": "Nguồn: Ngân hàng Nhà nước Việt Nam"
    }

    try:
        resp = requests.get(SBV_URL, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "lxml")

        text_content = soup.get_text(" ", strip=True)

        import re
        # Look for patterns like "4,5%" or "4.5%"
        rate_pattern = re.compile(r"(\d+[,.]?\d*)\s*%")
        rates_found = [_parse_rate(m.group(1)) for m in rate_pattern.finditer(text_content)]
        rates_found = [r for r in rates_found if r is not None]

        if len(rates_found) >= 2:
            result["refinancing_rate"] = rates_found[0]
            result["rediscount_rate"]  = rates_found[1]
            print(f"  ✓ SBV: Tái cấp vốn {rates_found[0]}% | Tái chiết khấu {rates_found[1]}%")
        else:
            # Known stable values as fallback (updated 2024)
            result["refinancing_rate"] = 4.5
            result["rediscount_rate"]  = 3.0
            result["note"] = "Lãi suất tham chiếu (SBV 2024) — kiểm tra lại tại sbv.gov.vn"
            print("  ⚠️  Dùng lãi suất SBV tham chiếu")

    except Exception as e:
        print(f"  ✗ Không lấy được lãi suất SBV: {e}")
        result["refinancing_rate"] = 4.5
        result["rediscount_rate"]  = 3.0
        result["note"] = "Lãi suất tham chiếu — không kết nối được sbv.gov.vn"

    return result


def _fallback_sample_rates() -> list[dict]:
    """
    Sample rates for demo / when scraping fails.
    Values reflect approximate market rates (2024-2025).
    """
    data = [
        ("Vietcombank",  "1 tháng",  3.0,  2.8),
        ("Vietcombank",  "3 tháng",  3.2,  3.0),
        ("Vietcombank",  "6 tháng",  4.6,  4.5),
        ("Vietcombank",  "12 tháng", 5.0,  4.9),
        ("BIDV",         "1 tháng",  3.1,  2.9),
        ("BIDV",         "3 tháng",  3.3,  3.1),
        ("BIDV",         "6 tháng",  4.7,  4.6),
        ("BIDV",         "12 tháng", 5.1,  5.0),
        ("Agribank",     "1 tháng",  3.0,  2.8),
        ("Agribank",     "3 tháng",  3.2,  3.0),
        ("Agribank",     "6 tháng",  4.6,  4.5),
        ("Agribank",     "12 tháng", 5.0,  4.9),
        ("Techcombank",  "1 tháng",  3.35, 3.1),
        ("Techcombank",  "3 tháng",  3.55, 3.3),
        ("Techcombank",  "6 tháng",  4.85, 4.7),
        ("Techcombank",  "12 tháng", 5.55, 5.3),
        ("MB Bank",      "1 tháng",  3.4,  3.2),
        ("MB Bank",      "3 tháng",  3.6,  3.4),
        ("MB Bank",      "6 tháng",  4.9,  4.8),
        ("MB Bank",      "12 tháng", 5.6,  5.4),
        ("VPBank",       "1 tháng",  3.5,  3.3),
        ("VPBank",       "3 tháng",  3.7,  3.5),
        ("VPBank",       "6 tháng",  5.0,  4.9),
        ("VPBank",       "12 tháng", 5.7,  5.5),
        ("HDBank",       "1 tháng",  3.55, 3.3),
        ("HDBank",       "3 tháng",  3.75, 3.5),
        ("HDBank",       "6 tháng",  5.1,  5.0),
        ("HDBank",       "12 tháng", 5.85, 5.6),
        ("TPBank",       "1 tháng",  3.5,  3.2),
        ("TPBank",       "3 tháng",  3.7,  3.5),
        ("TPBank",       "6 tháng",  5.0,  4.8),
        ("TPBank",       "12 tháng", 5.7,  5.5),
    ]
    return [
        {"bank": b, "term": t, "rate_online": ro, "rate_counter": rc}
        for b, t, ro, rc in data
    ]
