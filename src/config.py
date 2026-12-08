"""Central configuration for PhishGuard."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# File and directory paths
CONTENT_PATH = BASE_DIR / "content" / "site.json"
STYLE_PATH = BASE_DIR / "assets" / "style.css"
MODELS_DIR = BASE_DIR / "models"
MODEL_PATH = MODELS_DIR / "phishguard_model.joblib"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
SECRETS_PATH = BASE_DIR / ".streamlit" / "secrets.toml"

# Design tokens
FONT_FAMILY = "DM Sans"
MAX_WIDTH_PX = 1100
SEARCH_CARD_WIDTH_PX = 720

COLORS = {
    "bg": "#0b0c16",
    "text": "#e8f2ff",
    "muted": "#a7aec2",
    "accent": "#8cc4ff",
    "card": "#161929",
    "input": "#0e101d",
    "border": "#2f3a5c",
    "safe": "#7ee2a8",
    "phishing": "#ff8f8f",
    "active_pill": "#24406b",
    "unsure": "#8cc4ff",
}

# Model and LLM settings
USE_MOCK_MODEL = True
GEMINI_MODEL = "gemini-2.5-flash"

# Confidence thresholds (probability of phishing)
PHISHING_THRESHOLD = 0.65
SAFE_THRESHOLD = 0.35

# Input validation and UI limits
MAX_URL_LENGTH = 2048
RECENT_CHECKS_LIMIT = 5