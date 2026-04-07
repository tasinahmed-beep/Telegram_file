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


def load_settings() -> Settings:
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN is required.")

    db_path = Path(os.getenv("BOT_DB_PATH", "data/file_archive.db")).resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)

    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    return Settings(token=token, db_path=db_path, log_level=log_level)
