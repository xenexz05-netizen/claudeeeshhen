import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv("config.env")


def _bool(val: str) -> bool:
    return val.strip().lower() in ("true", "1", "yes", "t", "y")


class Var:
    API_ID: int = int(os.getenv("API_ID", "0"))
    API_HASH: str = os.getenv("API_HASH", "")
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    OWNER_ID: int = int(os.getenv("OWNER_ID", "0"))
    BIN_CHANNEL: int = int(os.getenv("BIN_CHANNEL", "0"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", os.getenv("POSTGRES_URL", os.getenv("DATABASE_URL", "")))

    _missing = [k for k, v in {
        "API_ID": API_ID, "API_HASH": API_HASH,
        "BOT_TOKEN": BOT_TOKEN, "OWNER_ID": OWNER_ID,
        "BIN_CHANNEL": BIN_CHANNEL,
    }.items() if not v]
    if _missing:
        raise ValueError(f"Missing required config: {', '.join(_missing)}")

    if not DATABASE_URL:
        raise ValueError(
            "Missing required config: DATABASE_URL\n"
            "Set DATABASE_URL in Replit Secrets to your PostgreSQL connection string.\n"
            "Free PostgreSQL at: https://neon.tech"
        )

    FQDN: str = os.getenv("FQDN", "localhost")
    HAS_SSL: bool = _bool(os.getenv("HAS_SSL", "True"))
    NO_PORT: bool = _bool(os.getenv("NO_PORT", "True"))
    PORT: int = int(os.getenv("PORT", "8080"))

    _protocol = "https" if _bool(os.getenv("HAS_SSL", "True")) else "http"
    _no_port = _bool(os.getenv("NO_PORT", "True"))
    _port_seg = "" if _no_port else f":{int(os.getenv('PORT', '8080'))}"
    _fqdn = os.getenv("FQDN", "localhost")
    URL: str = f"{_protocol}://{_fqdn}{_port_seg}/"

    WORKERS: int = int(os.getenv("WORKERS", "8"))
    SLEEP_THRESHOLD: int = int(os.getenv("SLEEP_THRESHOLD", "600"))
    PING_INTERVAL: int = int(os.getenv("PING_INTERVAL", "840"))

    FORCE_CHANNEL_ID: Optional[int] = int(os.getenv("FORCE_CHANNEL_ID", "0")) or None
    MAX_BATCH_FILES: int = int(os.getenv("MAX_BATCH_FILES", "50"))
    RATE_LIMIT_ENABLED: bool = _bool(os.getenv("RATE_LIMIT_ENABLED", "False"))
    MAX_FILES_PER_PERIOD: int = int(os.getenv("MAX_FILES_PER_PERIOD", "5"))
    RATE_LIMIT_PERIOD_MINUTES: int = int(os.getenv("RATE_LIMIT_PERIOD_MINUTES", "1"))
    MAX_QUEUE_SIZE: int = int(os.getenv("MAX_QUEUE_SIZE", "100"))
    GLOBAL_RATE_LIMIT: bool = _bool(os.getenv("GLOBAL_RATE_LIMIT", "False"))
    MAX_GLOBAL_REQUESTS_PER_MINUTE: int = int(os.getenv("MAX_GLOBAL_REQUESTS_PER_MINUTE", "60"))

    MULTI_CLIENT: bool = False
    NAME: str = os.getenv("NAME", "File2LinkBot")
    BOT_USERNAME: str = os.getenv("BOT_USERNAME", "filetolink_05bot")
