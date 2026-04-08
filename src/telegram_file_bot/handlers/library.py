from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.handlers.common import get_archive_service
from telegram_file_bot.keyboards.results import (
    empty_archive_keyboard,
    search_results_keyboard,
)
from telegram_file_bot.presenters import format_recent_records, format_stats
from telegram_file_bot.state import reset_flow


async def show_recent(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reset_flow(context)
    service = get_archive_service(context)
    records = service.recent_files(update.effective_user.id)

    if update.callback_query:
        await update.callback_query.answer()

    if not records:
        await _send_or_edit(
            update,
            "Recent Files\nNo files stored yet.",
            empty_archive_keyboard(),
        )
        return

    await _send_or_edit(
        update,
        format_recent_records(records),
        search_results_keyboard(records),
    )


async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reset_flow(context)
    service = get_archive_service(context)
    stats = service.user_stats(update.effective_user.id)
    if update.callback_query:
        await update.callback_query.answer()
    await _send_or_edit(
        update,
        format_stats(stats),
        empty_archive_keyboard(),
    )


async def _send_or_edit(update: Update, text: str, reply_markup) -> None:
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup)
        return

    await update.message.reply_text(text, reply_markup=reply_markup)
