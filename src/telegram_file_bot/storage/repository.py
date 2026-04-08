from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sqlite3

from telegram_file_bot.models import StoredFile, UserStats
from telegram_file_bot.storage.schema import SCHEMA_SQL


class FileRepository:
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(SCHEMA_SQL)

    def create_record(
        self,
        *,
        user_id: int,
        chat_id: int,
        message_id: int,
        media_type: str,
        original_name: str,
        title: str,
        description: str,
    ) -> StoredFile:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO stored_files (
                    user_id, chat_id, message_id, media_type,
                    original_name, title, description
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, chat_id, message_id, media_type, original_name, title, description),
            )
            record_id = cursor.lastrowid
            reference_code = f"REF-{record_id:06d}"
            connection.execute(
                "UPDATE stored_files SET reference_code = ? WHERE id = ?",
                (reference_code, record_id),
            )
            row = connection.execute(
                "SELECT * FROM stored_files WHERE id = ?",
                (record_id,),
            ).fetchone()
        return self._row_to_model(row)

    def get_by_reference(self, user_id: int, reference_code: str) -> StoredFile | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM stored_files
                WHERE user_id = ? AND reference_code = ?
                """,
                (user_id, reference_code.strip().upper()),
            ).fetchone()
        return self._row_to_model(row) if row else None

    def get_by_id(self, user_id: int, record_id: int) -> StoredFile | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM stored_files
                WHERE user_id = ? AND id = ?
                """,
                (user_id, record_id),
            ).fetchone()
        return self._row_to_model(row) if row else None

    def search(self, user_id: int, query: str, limit: int = 10) -> list[StoredFile]:
        needle = f"%{query.strip()}%"
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM stored_files
                WHERE user_id = ?
                  AND (
                      reference_code LIKE ?
                      OR title LIKE ?
                      OR description LIKE ?
                      OR original_name LIKE ?
                  )
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, needle, needle, needle, needle, limit),
            ).fetchall()
        return [self._row_to_model(row) for row in rows]

    def update_record(
        self,
        *,
        user_id: int,
        record_id: int,
        title: str,
        description: str,
    ) -> StoredFile | None:
        with self._connect() as connection:
            connection.execute(
                """
                UPDATE stored_files
                SET title = ?, description = ?
                WHERE user_id = ? AND id = ?
                """,
                (title, description, user_id, record_id),
            )
            row = connection.execute(
                """
                SELECT * FROM stored_files
                WHERE user_id = ? AND id = ?
                """,
                (user_id, record_id),
            ).fetchone()
        return self._row_to_model(row) if row else None

    def delete_record(self, user_id: int, record_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                DELETE FROM stored_files
                WHERE user_id = ? AND id = ?
                """,
                (user_id, record_id),
            )
        return cursor.rowcount > 0

    def list_recent(self, user_id: int, limit: int = 6) -> list[StoredFile]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM stored_files
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
        return [self._row_to_model(row) for row in rows]

    def get_user_stats(self, user_id: int) -> UserStats:
        with self._connect() as connection:
            total_files = connection.execute(
                "SELECT COUNT(*) FROM stored_files WHERE user_id = ?",
                (user_id,),
            ).fetchone()[0]
            latest_row = connection.execute(
                """
                SELECT reference_code FROM stored_files
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (user_id,),
            ).fetchone()
            media_rows = connection.execute(
                """
                SELECT media_type, COUNT(*) AS total
                FROM stored_files
                WHERE user_id = ?
                GROUP BY media_type
                ORDER BY total DESC, media_type ASC
                """,
                (user_id,),
            ).fetchall()

        return UserStats(
            total_files=total_files,
            latest_reference=latest_row["reference_code"] if latest_row else None,
            media_counts={row["media_type"]: row["total"] for row in media_rows},
        )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _row_to_model(self, row: sqlite3.Row) -> StoredFile:
        return StoredFile(
            id=row["id"],
            user_id=row["user_id"],
            reference_code=row["reference_code"],
            chat_id=row["chat_id"],
            message_id=row["message_id"],
            media_type=row["media_type"],
            original_name=row["original_name"],
            title=row["title"],
            description=row["description"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
