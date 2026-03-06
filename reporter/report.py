"""
reporter/report.py
Generate a self-contained, dark-mode HTML morning briefing report.
"""

import os
from datetime import datetime
from typing import Optional
from config import OUTPUT_DIR

CATEGORY_META = {
    "model_release": {"label": "🚀 Phát hành Mô hình (Model Release)",  "color": "#a78bfa"},
    "research":      {"label": "🔬 Nghiên cứu (Research)",               "color": "#34d399"},
    "business":      {"label": "💼 Kinh doanh (Business)",               "color": "#60a5fa"},
    "regulation":    {"label": "⚖️ Chính sách & Quy định (Regulation)", "color": "#fbbf24"},
}


def _delta_badge(delta: Optional[float]) -> str:
    if delta is None:
        return '<span class="badge badge-neutral">—</span>'
    if delta > 0:
        return f'<span class="badge badge-up">▲ +{delta:.2f}%</span>'
    if delta < 0:
        return f'<span class="badge badge-down">▼ {delta:.2f}%</span>'
    return '<span class="badge badge-neutral">= 0%</span>'


def _build_rate_table(rates: list[dict]) -> str:
    if not rates:
        return '<p class="no-data">⚠️ Không lấy được dữ liệu lãi suất hôm nay.</p>'

    # Organise: {bank: {term: row}}
    banks = []
    terms_ordered = ["1 tháng", "3 tháng", "6 tháng", "12 tháng", "24 tháng"]
    bank_term_map: dict[str, dict] = {}
    for r in rates:
        b, t = r["bank"], r["term"]
        if b not in bank_term_map:
            bank_term_map[b] = {}
            banks.append(b)
        bank_term_map[b][t] = r

    # Find max online rate per term
    max_per_term: dict[str, float] = {}
    for t in terms_ordered:
        vals = [
            bank_term_map[b][t]["rate_online"]
            for b in banks
            if t in bank_term_map[b] and bank_term_map[b][t].get("rate_online") is not None
        ]
        if vals:
            max_per_term[t] = max(vals)

    terms_available = [t for t in terms_ordered if any(t in bank_term_map[b] for b in banks)]

    html = '<div class="table-wrapper"><table class="rate-table">'
    # Header
    html += "<thead><tr><th>Ngân hàng</th>"
    for t in terms_available:
        html += f"<th>{t}</th>"
    html += "</tr></thead><tbody>"

    for bank in banks:
        html += f"<tr><td class='bank-name'>{bank}</td>"
        for t in terms_available:
            row = bank_term_map[bank].get(t)
            if row:
                ro = row.get("rate_online")
                dl = row.get("delta_online")
                is_max = ro is not None and max_per_term.get(t) == ro
                cell_class = "rate-cell max-rate" if is_max else "rate-cell"
                rate_str = f"{ro:.2f}%" if ro is not None else "—"
                html += (
                    f'<td class="{cell_class}">'
                    f'<span class="rate-val">{rate_str}</span>'
                    f'{_delta_badge(dl)}'
                    f"</td>"
                )
            else:
                html += "<td class='rate-cell'>—</td>"
        html += "</tr>"

    html += "</tbody></table></div>"
    return html


def _build_news_section(articles: list[dict]) -> str:
    if not articles:
        return '<p class="no-data">⚠️ Không có tin tức AI trong 24 giờ qua.</p>'

    # Group by category
    from collections import defaultdict
    grouped: dict[str, list] = defaultdict(list)
    for a in articles:
        grouped[a.get("category", "business")].append(a)

    html = ""
    for cat in ["model_release", "research", "business", "regulation"]:
        items = grouped.get(cat, [])
        if not items:
            continue
        meta = CATEGORY_META[cat]
        html += f'<div class="cat-group">'
        html += f'<h3 class="cat-label" style="color:{meta["color"]}">{meta["label"]}</h3>'
        html += '<div class="news-grid">'
        for art in items:
            src_badge  = f'<span class="source-badge">{art.get("source","")}</span>'
            pub        = art.get("published","")
            pub_str    = f'<span class="pub-time">{pub}</span>' if pub else ""
            summary    = art.get("summary","")
            summary_el = f'<p class="art-summary">{summary}</p>' if summary else ""
            html += (
                f'<a class="news-card" href="{art["url"]}" target="_blank">'
                f'<div class="card-header">{src_badge}{pub_str}</div>'
                f'<h4 class="art-title">{art["title"]}</h4>'
                f'{summary_el}'
                f'<span class="read-more">📖 Xem bài gốc (tiếng Anh) →</span>'
                f"</a>"
            )
        html += "</div></div>"
    return html


def _build_model_section(updates: list[dict]) -> str:
    if not updates:
        return '<p class="no-data">Không có cập nhật mô hình (model update) nào trong 7 ngày qua.</p>'

    html = '<div class="model-grid">'
    for u in updates:
        html += (
            f'<a class="model-card" href="{u["url"]}" target="_blank">'
            f'<span class="model-name">{u["model"]}</span>'
            f'<p class="model-title">{u["title"]}</p>'
            f'<span class="model-date">📅 Ngày đăng: {u.get("published","")}</span>'
            f"</a>"
        )
    html += "</div>"
    return html


def generate_report(
    articles: list[dict],
    rates: list[dict],
    model_updates: list[dict],
    sbv_rate: Optional[dict],
) -> str:
    """
    Generate the HTML report and save to OUTPUT_DIR.
    Returns the absolute path to the file.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    now = datetime.now()
    date_str  = now.strftime("%d/%m/%Y")
    day_vn    = ["Thứ Hai","Thứ Ba","Thứ Tư","Thứ Năm","Thứ Sáu","Thứ Bảy","Chủ Nhật"][now.weekday()]
    timestamp = now.strftime("%H:%M:%S")
    filename  = f"briefing_{now.strftime('%Y-%m-%d')}.html"
    filepath  = os.path.join(OUTPUT_DIR, filename)

    sbv_html = ""
    if sbv_rate:
        rf = sbv_rate.get("refinancing_rate")
        rd = sbv_rate.get("rediscount_rate")
        note = sbv_rate.get("note", "")
        sbv_html = (
            f'<div class="sbv-banner">'
            f'<span>🏛️ <b>Ngân hàng Nhà nước Việt Nam (State Bank of Vietnam — SBV)</b></span>'
            f'<span>Lãi suất tái cấp vốn (Refinancing Rate): <b>{rf}%</b></span>'
            f'<span>Lãi suất tái chiết khấu (Rediscount Rate): <b>{rd}%</b></span>'
            f'<span class="sbv-note">{note}</span>'
            f"</div>"
        )

    rate_html      = _build_rate_table(rates)
    news_html      = _build_news_section(articles)
    model_html     = _build_model_section(model_updates)
    total_articles = len(articles)
    total_rates    = len(rates)

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Morning Briefing — {date_str}</title>
<style>
  :root {{
    --bg:       #0f1117;
    --surface:  #1a1d27;
    --surface2: #22263a;
    --border:   #2d3150;
    --text:     #e2e8f0;
    --muted:    #8892b0;
    --accent:   #7c3aed;
    --accent2:  #4f46e5;
    --green:    #34d399;
    --red:      #f87171;
    --gold:     #fbbf24;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: var(--bg); color: var(--text);
    font-size: 14px; line-height: 1.6;
  }}

  /* ── Header ── */
  .hero {{
    background: linear-gradient(135deg, #1a0533 0%, #0f1117 40%, #001533 100%);
    border-bottom: 1px solid var(--border);
    padding: 40px 32px 32px;
    text-align: center;
  }}
  .hero-eyebrow {{ color: var(--muted); font-size: 12px; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 8px; }}
  .hero-title {{
    font-size: clamp(28px, 4vw, 48px); font-weight: 800;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 6px;
  }}
  .hero-sub {{ color: var(--muted); font-size: 13px; }}
  .hero-stats {{ margin-top: 20px; display: flex; gap: 24px; justify-content: center; flex-wrap: wrap; }}
  .stat-pill {{
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 20px; padding: 6px 16px; font-size: 12px; color: var(--muted);
  }}
  .stat-pill b {{ color: var(--text); }}

  /* ── Layout ── */
  .container {{ max-width: 1200px; margin: 0 auto; padding: 32px 20px; }}
  .section {{ margin-bottom: 48px; }}
  .section-title {{
    font-size: 20px; font-weight: 700; margin-bottom: 20px;
    padding-bottom: 10px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; gap: 10px;
  }}

  /* ── SBV Banner ── */
  .sbv-banner {{
    background: linear-gradient(90deg, #1a1233, #1a2533);
    border: 1px solid #3d3060; border-radius: 10px;
    padding: 14px 20px; margin-bottom: 24px;
    display: flex; gap: 24px; flex-wrap: wrap; align-items: center;
    font-size: 13px;
  }}
  .sbv-banner b {{ color: #a78bfa; }}
  .sbv-note {{ color: var(--muted); font-size: 11px; margin-left: auto; }}

  /* ── Rate table ── */
  .table-wrapper {{ overflow-x: auto; border-radius: 12px; border: 1px solid var(--border); }}
  .rate-table {{ width: 100%; border-collapse: collapse; }}
  .rate-table th {{
    background: var(--surface2); color: var(--muted);
    font-size: 12px; text-transform: uppercase; letter-spacing: 1px;
    padding: 12px 14px; text-align: center; white-space: nowrap;
  }}
  .rate-table th:first-child {{ text-align: left; }}
  .rate-table tr:nth-child(even) td {{ background: #151820; }}
  .bank-name {{ padding: 12px 14px; font-weight: 600; white-space: nowrap; }}
  .rate-cell {{ padding: 10px 14px; text-align: center; }}
  .max-rate {{ background: rgba(167, 139, 250, 0.08) !important; }}
  .max-rate .rate-val {{ color: #a78bfa; font-weight: 700; }}
  .rate-val {{ display: block; font-size: 15px; }}
  .badge {{ display: inline-block; font-size: 10px; border-radius: 4px; padding: 1px 5px; margin-top: 3px; }}
  .badge-up      {{ background: rgba(52,211,153,.15); color: var(--green); }}
  .badge-down    {{ background: rgba(248,113,113,.15); color: var(--red); }}
  .badge-neutral {{ background: var(--surface2); color: var(--muted); }}

  /* ── Model tracker ── */
  .model-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 14px; }}
  .model-card {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 10px; padding: 16px; text-decoration: none; color: var(--text);
    transition: border-color .2s, transform .2s;
    display: flex; flex-direction: column; gap: 8px;
  }}
  .model-card:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
  .model-name {{ font-size: 11px; text-transform: uppercase; letter-spacing: 1px; color: #a78bfa; font-weight: 700; }}
  .model-title {{ font-size: 13px; line-height: 1.5; flex: 1; }}
  .model-date  {{ font-size: 11px; color: var(--muted); }}

  /* ── News ── */
  .cat-group {{ margin-bottom: 32px; }}
  .cat-label {{ font-size: 14px; font-weight: 700; margin-bottom: 12px; display: flex; align-items: center; gap: 6px; }}
  .news-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; }}
  .news-card {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 12px; padding: 18px; text-decoration: none; color: var(--text);
    transition: border-color .2s, transform .2s; display: flex; flex-direction: column; gap: 10px;
  }}
  .news-card:hover {{ border-color: var(--accent2); transform: translateY(-2px); }}
  .card-header {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .source-badge {{
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 6px; padding: 2px 8px; font-size: 10px; color: var(--muted);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 160px;
  }}
  .pub-time {{ font-size: 10px; color: var(--muted); white-space: nowrap; }}
  .art-title {{ font-size: 14px; font-weight: 600; line-height: 1.5; flex: 1; }}
  .art-summary {{ font-size: 12px; color: var(--muted); line-height: 1.6; }}
  .read-more {{ font-size: 11px; color: #60a5fa; margin-top: auto; }}

  /* ── Footer ── */
  .footer {{
    border-top: 1px solid var(--border); margin-top: 48px; padding: 24px 20px;
    text-align: center; color: var(--muted); font-size: 12px;
  }}
  .no-data {{ color: var(--muted); font-style: italic; padding: 20px; }}

  @media (max-width: 600px) {{
    .hero {{ padding: 28px 16px 24px; }}
    .container {{ padding: 20px 14px; }}
    .news-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>

<div class="hero">
  <p class="hero-eyebrow">Morning Briefing</p>
  <h1 class="hero-title">🌅 {day_vn}, {date_str}</h1>
  <p class="hero-sub">Cập nhật lúc {timestamp} · Dữ liệu tự động thu thập</p>
  <div class="hero-stats">
    <span class="stat-pill">📰 <b>{total_articles}</b> tin công nghệ AI (24h)</span>
    <span class="stat-pill">🏦 <b>{total_rates}</b> mức lãi suất ngân hàng</span>
    <span class="stat-pill">🤖 <b>{len(model_updates)}</b> cập nhật mô hình (model update) trong 7 ngày</span>
  </div>
</div>

<div class="container">

  <!-- Theo dõi cập nhật mô hình AI -->
  <div class="section">
    <h2 class="section-title">🤖 Theo dõi Cập nhật Mô hình AI <span style="font-size:13px;color:var(--muted);font-weight:400">(AI Model Release Tracker — 7 ngày qua)</span></h2>
    {model_html}
  </div>

  <!-- Lãi suất Ngân hàng -->
  <div class="section">
    <h2 class="section-title">🏦 Lãi suất Tiết kiệm Ngân hàng</h2>
    {sbv_html}
    {rate_html}
    <p style="font-size:11px;color:var(--muted);margin-top:10px;">
      🟣 Nền tím = lãi suất gửi online cao nhất kỳ hạn đó &nbsp;|&nbsp; ▲▼ = biến động so với hôm qua (delta)
    </p>
  </div>

  <!-- Tin tức AI -->
  <div class="section">
    <h2 class="section-title">📰 Tin tức Công nghệ Trí tuệ Nhân tạo (AI) Thế giới <span style="font-size:13px;color:var(--muted);font-weight:400">(24 giờ qua)</span></h2>
    {news_html}
  </div>

</div>

<div class="footer">
  Tạo tự động bởi <b>Hệ thống Bản tin Buổi sáng (Morning Briefing System)</b> · {day_vn} {date_str} lúc {timestamp}<br>
  Nguồn dữ liệu (Data Sources): TechCrunch · VentureBeat · The Verge · MIT Tech Review · OpenAI · Hugging Face · laisuatnganhang.vn · Ngân hàng Nhà nước (SBV)
</div>

</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n✅ Báo cáo đã tạo: {filepath}")
    return filepath
