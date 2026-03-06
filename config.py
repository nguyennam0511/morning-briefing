# ============================================================
#  Morning Briefing — Central Configuration
#  Chỉnh sửa tại đây, không cần sửa code logic
# ============================================================

# ── AI News RSS Feeds ────────────────────────────────────────
AI_FEEDS = [
    {"name": "TechCrunch AI",   "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
    {"name": "VentureBeat AI",  "url": "https://venturebeat.com/ai/feed/"},
    {"name": "The Verge AI",    "url": "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml"},
    {"name": "MIT Tech Review", "url": "https://www.technologyreview.com/feed/"},
    {"name": "OpenAI Blog",     "url": "https://openai.com/blog/rss.xml"},
    {"name": "Hugging Face",    "url": "https://huggingface.co/blog/feed.xml"},
    {"name": "Google AI Blog",  "url": "https://blog.research.google/feeds/posts/default/-/artificial%20intelligence"},
]

# ── AI Model Tracker ─────────────────────────────────────────
AI_MODELS = [
    {
        "name": "GPT / OpenAI",
        "keywords": ["gpt-5", "gpt-4", "o1", "o3", "o4", "openai model", "chatgpt update"],
        "feed_url": "https://openai.com/blog/rss.xml",
    },
    {
        "name": "Claude / Anthropic",
        "keywords": ["claude 3", "claude 4", "claude sonnet", "claude opus", "claude haiku"],
        "feed_url": "https://www.anthropic.com/news/rss",
    },
    {
        "name": "Gemini / Google",
        "keywords": ["gemini 2", "gemini ultra", "gemini pro", "gemini flash", "gemini update"],
        "feed_url": "https://blog.google/technology/ai/rss/",
    },
    {
        "name": "Llama / Meta",
        "keywords": ["llama 3", "llama 4", "meta ai", "llama update", "open source llm"],
        "feed_url": "https://ai.meta.com/blog/rss/",
    },
]

# ── Bank Rate Sources ─────────────────────────────────────────
BANK_RATE_URL    = "https://laisuatnganhang.vn/"
SBV_URL          = "https://www.sbv.gov.vn/webcenter/portal/vi/menu/rm/ls"

BANKS_TO_TRACK = [
    "Vietcombank", "BIDV", "Agribank",
    "Techcombank", "MB Bank", "VPBank",
    "HDBank", "TPBank",
]

TERMS_TO_TRACK = ["1 tháng", "3 tháng", "6 tháng", "12 tháng", "24 tháng"]

# ── Thresholds & Filters ──────────────────────────────────────
HOURS_LOOKBACK      = 24    # Lọc tin trong N giờ qua
MODEL_DAYS_LOOKBACK = 7     # Theo dõi model release trong N ngày
MAX_PER_FEED        = 5     # Số bài tối đa mỗi nguồn RSS
DEDUP_DAYS          = 3     # Kiểm tra trùng trong N ngày gần nhất
RATE_ALERT_DELTA    = 0.3   # % thay đổi lãi suất để flag cảnh báo
RATE_MIN_VALID      = 0.5   # Lãi suất < giá trị này → suspicious
RATE_MAX_VALID      = 20.0  # Lãi suất > giá trị này → suspicious

# ── Paths ────────────────────────────────────────────────────
import os
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DB_PATH    = os.path.join(BASE_DIR, "data", "briefing.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# ── HTTP ─────────────────────────────────────────────────────
REQUEST_TIMEOUT  = 12   # seconds
REQUEST_HEADERS  = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}
