import os
from pathlib import Path
from enum import IntEnum, StrEnum
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

BASE_DIR = Path(__file__).parent.parent

# --- Enums ---

class MoodScale(IntEnum):
    VERY_LOW  = 1
    LOW       = 2
    NEUTRAL   = 3
    HIGH      = 4
    VERY_HIGH = 5

class ActivityCategory(StrEnum):
    CODING        = "coding"
    COMMUNICATION = "communication"
    BROWSING      = "browsing"
    MEDIA         = "media"
    OTHER         = "other"

class BurnoutRisk(StrEnum):
    LOW    = "low"
    MEDIUM = "medium"
    HIGH   = "high"

# --- Intervals ---

class Intervals:
    SCREENSHOT_MINUTES    = 15
    ACTIVITY_SECONDS      = 60
    MOOD_HOURS            = 2
    IDLE_THRESHOLD_SECONDS = 300   # 5 min of no input = idle

# --- Paths ---

SCREENSHOTS_DIR = BASE_DIR / "screenshots"
REPORTS_DIR     = BASE_DIR / "reports"
DB_PATH         = BASE_DIR / "productivity.db"

SCREENSHOTS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# --- Retention ---

RETENTION_DAYS = 30

# --- DeepSeek ---

DEEPSEEK_API_KEY    = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL   = "https://api.deepseek.com"
DEEPSEEK_CHAT_MODEL = "deepseek-chat"
DEEPSEEK_VL_MODEL   = "deepseek-vl2"   # Vision model for screenshot analysis
