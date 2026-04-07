from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import MENU, WAITING_SEARCH
from telegram_file_bot.handlers.common import get_archive_service
from telegram_file_bot.keyboards.menu import cancel_keyboard
from telegram_file_bot.keyboards.results import empty_archive_keyboard, search_results_keyboard
from telegram_file_bot.presenters import format_search_results


async def begin_search(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Send any reference, title, keyword, description, or file name to search.",
        reply_markup=cancel_keyboard(),
    )
    return WAITING_SEARCH


async def run_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    service = get_archive_service(context)
    records = service.search(update.effective_user.id, update.message.text)

    if not records:
        await update.message.reply_text(
            "No matching files found.\nTry another keyword or upload a new file.",
            reply_markup=empty_archive_keyboard(),
        )
        return WAITING_SEARCH

    await update.message.reply_text(
        format_search_results(update.message.text, records),
        reply_markup=search_results_keyboard(records),
    )
    return MENU
