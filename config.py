
APP_NAME = "MarketMind AI"
VERSION = "2.0.0"

MARKET_URL = "https://op-tracker.de/public/markt"

SCAN_INTERVAL_MINUTES = 10
MAX_PAGES = 18

DEFAULT_FEE_PERCENT = 0.0
DEFAULT_TARGET_GROWTH = 10.0
DEFAULT_MIN_ORDERS = 5

DATABASE_PATH = "data/marketmind.db"

SCORING_WEIGHTS = {
    "profit": 0.40,
    "liquidity": 0.25,
    "demand": 0.15,
    "trend": 0.10,
    "data_quality": 0.10
}

