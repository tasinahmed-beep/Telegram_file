from __future__ import annotations

from telegram.ext import ContextTypes

from telegram_file_bot.constants import MODE_IDLE


MODE_KEY = "mode"
PENDING_UPLOAD_KEY = "pending_upload"
PENDING_EDIT_KEY = "pending_edit"


def get_mode(context: ContextTypes.DEFAULT_TYPE) -> str:
    return context.user_data.get(MODE_KEY, MODE_IDLE)


def set_mode(context: ContextTypes.DEFAULT_TYPE, mode: str) -> None:
    context.user_data[MODE_KEY] = mode


def reset_flow(context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop(MODE_KEY, None)
    context.user_data.pop(PENDING_UPLOAD_KEY, None)
    context.user_data.pop(PENDING_EDIT_KEY, None)
