from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class PendingUpload:
    chat_id: int
    message_id: int
    media_type: str
    original_name: str
    title: str = ""
    description: str = ""


@dataclass(slots=True)
class PendingEdit:
    record_id: int
    title: str
    description: str


@dataclass(slots=True)
class StoredFile:
    id: int
    user_id: int
    reference_code: str
    chat_id: int
    message_id: int
    media_type: str
    original_name: str
    title: str
    description: str
    created_at: datetime


@dataclass(slots=True)
class UserStats:
    total_files: int
    latest_reference: str | None
    media_counts: dict[str, int]
