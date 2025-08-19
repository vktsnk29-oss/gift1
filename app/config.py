from __future__ import annotations
import os

def _get_env_list(name: str) -> list[int]:
    raw = os.getenv(name, "")
    out = []
    for x in raw.split(","):
        x = x.strip()
        if x.isdigit():
            out.append(int(x))
    return out

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")
    ADMIN_IDS = set(_get_env_list("ADMIN_IDS"))
    DATABASE_URL = os.getenv("DATABASE_URL", "")
    USE_WEBHOOK = os.getenv("USE_WEBHOOK", "1") == "1"
    WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")
    WEBHOOK_SECRET_TOKEN = os.getenv("WEBHOOK_SECRET_TOKEN", "change-me")
    URL_PATH = os.getenv("URL_PATH", "/tg/webhook")
    LISTEN_ADDR = os.getenv("LISTEN_ADDR", "0.0.0.0")
    PORT = int(os.getenv("PORT", "8080"))

    BUSINESS_CONNECTION_ID = os.getenv("BUSINESS_CONNECTION_ID", "")
    AUTO_UPGRADE_PERIOD_MIN = int(os.getenv("AUTO_UPGRADE_PERIOD_MIN", "15"))
    REFERRAL_PCT = float(os.getenv("REFERRAL_PCT", "5.0"))
