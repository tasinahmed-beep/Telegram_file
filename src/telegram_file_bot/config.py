from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    token: str
    db_path: Path
    log_level: str
    run_mode: str
    webhook_base_url: str
    webhook_path: str
    webhook_port: int
    webhook_listen: str
    webhook_secret_token: str


def load_settings() -> Settings:
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN is required.")

    db_path = Path(os.getenv("BOT_DB_PATH", "data/file_archive.db")).resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)

    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    run_mode = os.getenv("BOT_RUN_MODE", "polling").strip().lower()
    webhook_base_url = os.getenv("WEBHOOK_BASE_URL", "").strip().rstrip("/")
    webhook_path = os.getenv("WEBHOOK_PATH", "telegram").strip().strip("/")
    webhook_port = int(os.getenv("WEBHOOK_PORT", os.getenv("PORT", "8080")).strip())
    webhook_listen = os.getenv("WEBHOOK_LISTEN", "0.0.0.0").strip()
    webhook_secret_token = os.getenv("WEBHOOK_SECRET_TOKEN", "").strip()

    if run_mode not in {"polling", "webhook"}:
        raise ValueError("BOT_RUN_MODE must be either 'polling' or 'webhook'.")

    if run_mode == "webhook" and not webhook_base_url:
        raise ValueError("WEBHOOK_BASE_URL is required when BOT_RUN_MODE=webhook.")

    return Settings(
        token=token,
        db_path=db_path,
        log_level=log_level,
        run_mode=run_mode,
        webhook_base_url=webhook_base_url,
        webhook_path=webhook_path,
        webhook_port=webhook_port,
        webhook_listen=webhook_listen,
        webhook_secret_token=webhook_secret_token,
    )
