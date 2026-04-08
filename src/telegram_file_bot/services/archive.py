from __future__ import annotations

from telegram import Bot, Message

from telegram_file_bot.models import PendingUpload, StoredFile, UserStats
from telegram_file_bot.storage.repository import FileRepository


class ArchiveService:
    def __init__(self, repository: FileRepository) -> None:
        self._repository = repository

    def prepare_pending_upload(self, message: Message) -> PendingUpload:
        if message.document:
            return PendingUpload(message.chat_id, message.message_id, "document", message.document.file_name or "document")
        if message.photo:
            return PendingUpload(message.chat_id, message.message_id, "photo", "photo")
        if message.video:
            return PendingUpload(message.chat_id, message.message_id, "video", message.video.file_name or "video")
        if message.audio:
            return PendingUpload(message.chat_id, message.message_id, "audio", message.audio.file_name or "audio")
        if message.voice:
            return PendingUpload(message.chat_id, message.message_id, "voice", "voice-note")
        if message.animation:
            return PendingUpload(message.chat_id, message.message_id, "animation", message.animation.file_name or "animation")
        raise ValueError("Unsupported attachment type.")

    def save_pending_upload(self, user_id: int, pending: PendingUpload) -> StoredFile:
        return self._repository.create_record(
            user_id=user_id,
            chat_id=pending.chat_id,
            message_id=pending.message_id,
            media_type=pending.media_type,
            original_name=pending.original_name,
            title=pending.title.strip() or pending.original_name,
            description=pending.description.strip(),
        )

    def find_by_reference(self, user_id: int, reference_code: str) -> StoredFile | None:
        return self._repository.get_by_reference(user_id, reference_code)

    def find_by_id(self, user_id: int, record_id: int) -> StoredFile | None:
        return self._repository.get_by_id(user_id, record_id)

    def search(self, user_id: int, query: str) -> list[StoredFile]:
        return self._repository.search(user_id, query)

    def recent_files(self, user_id: int, limit: int = 6) -> list[StoredFile]:
        return self._repository.list_recent(user_id, limit)

    def user_stats(self, user_id: int) -> UserStats:
        return self._repository.get_user_stats(user_id)

    def update_record(
        self,
        *,
        user_id: int,
        record_id: int,
        title: str,
        description: str,
    ) -> StoredFile | None:
        return self._repository.update_record(
            user_id=user_id,
            record_id=record_id,
            title=title,
            description=description,
        )

    def delete_record(self, user_id: int, record_id: int) -> bool:
        return self._repository.delete_record(user_id, record_id)

    async def send_file(self, bot: Bot, target_chat_id: int, stored_file: StoredFile) -> None:
        await bot.copy_message(
            chat_id=target_chat_id,
            from_chat_id=stored_file.chat_id,
            message_id=stored_file.message_id,
        )
