# 🌅 Morning Briefing System

Hệ thống tự động thu thập và tổng hợp **tin tức AI thế giới** và **lãi suất ngân hàng Việt Nam** thành một báo cáo HTML đẹp mỗi buổi sáng.

> Toàn bộ nội dung báo cáo được dịch sang **tiếng Việt** tự động. Thuật ngữ chuyên ngành có kèm tiếng Anh trong ngoặc.

---

## ✨ Tính năng

- 📰 **Thu thập tin AI** từ 7+ nguồn RSS uy tín (TechCrunch, OpenAI Blog, MIT Tech Review, Hugging Face...)
- 🤖 **Theo dõi cập nhật mô hình AI** (GPT, Claude, Gemini, Llama) trong 7 ngày qua
- 🏦 **Lãi suất ngân hàng** — 8 ngân hàng lớn, so sánh theo kỳ hạn, hiển thị biến động ↑↓ so hôm qua
- 🏛️ **Lãi suất điều hành SBV** — Ngân hàng Nhà nước Việt Nam
- 🌐 **Dịch tự động** tiêu đề + tóm tắt sang tiếng Việt (Google Translate)
- 🗄️ **Lưu lịch sử** vào SQLite — tính delta lãi suất hàng ngày
- ♻️ **Loại bỏ trùng lặp** — theo URL và độ tương đồng tiêu đề
- 🏷️ **Phân loại tin** — Phát hành Mô hình / Nghiên cứu / Kinh doanh / Chính sách

---

## 🏗️ Kiến trúc

```
morning-briefing/
├── main.py                  # Orchestrator — chạy toàn bộ
├── config.py                # Cấu hình tập trung (feeds, ngân hàng, thresholds)
├── collectors/
│   ├── ai_news.py           # Fetch RSS song song
│   ├── ai_models.py         # Theo dõi model release
│   └── bank_rates.py        # Scrape lãi suất + SBV
├── processors/
│   ├── dedup.py             # Loại bài trùng
│   ├── classifier.py        # Phân loại 4 nhóm
│   ├── validator.py         # Kiểm tra chất lượng dữ liệu
│   └── translate.py         # Dịch sang tiếng Việt
├── storage/
│   └── database.py          # SQLite — lịch sử & delta
├── reporter/
│   └── report.py            # Tạo báo cáo HTML dark-mode
├── data/                    # SQLite DB (tự tạo)
└── output/                  # Báo cáo HTML theo ngày
```

---

## 🚀 Cài đặt & Chạy

### Yêu cầu
- Python 3.9+

### Cài đặt

```bash
git clone https://github.com/YOUR_USERNAME/morning-briefing.git
cd morning-briefing
pip install -r requirements.txt
```

### Chạy

```bash
python main.py
```

Báo cáo HTML tự động mở trong trình duyệt sau ~10 giây.

---

## ⚙️ Cấu hình

Chỉnh sửa `config.py` để:
- Thêm/bỏ nguồn RSS tin tức
- Thêm/bỏ ngân hàng theo dõi
- Điều chỉnh số bài tối đa mỗi nguồn
- Thay đổi ngưỡng cảnh báo lãi suất

---

## 📊 Ví dụ báo cáo

Báo cáo HTML tự chứa (không cần internet để xem), dark mode, bao gồm:

| Phần | Nội dung |
|---|---|
| Theo dõi Mô hình AI | GPT/Claude/Gemini/Llama updates mới nhất |
| Lãi suất Ngân hàng | Bảng so sánh + delta ↑↓ + highlight max |
| Tin tức AI | Phân loại theo nhóm, dịch tiếng Việt |

---

## 🗓️ Tự động hóa (macOS)

Chạy mỗi sáng lúc 7:00 bằng cron:

```bash
crontab -e
# Thêm dòng:
0 7 * * * cd /path/to/morning-briefing && python main.py
```

---

## 📦 Dependencies

| Thư viện | Chức năng |
|---|---|
| `requests` | HTTP client |
| `beautifulsoup4` + `lxml` | HTML scraping |
| `feedparser` | RSS reader |
| `deep-translator` | Dịch tự động (Google) |

---

## 🗺️ Lộ trình

- [ ] v1.1 — Cảnh báo Telegram khi lãi suất thay đổi > 0.3%
- [ ] v1.2 — Biểu đồ trend lãi suất 30 ngày
- [ ] v2.0 — Tóm tắt tin AI bằng Gemini API

---

## 📄 License

MIT License
