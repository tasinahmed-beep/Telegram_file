from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import MODE_SEARCH
from telegram_file_bot.handlers.common import get_archive_service
from telegram_file_bot.keyboards.menu import cancel_keyboard
from telegram_file_bot.keyboards.results import empty_archive_keyboard, record_actions_keyboard, search_results_keyboard
from telegram_file_bot.presenters import format_exact_match, format_record, format_search_results
from telegram_file_bot.services.reference import looks_like_reference
from telegram_file_bot.state import reset_flow, set_mode


async def begin_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    set_mode(context, MODE_SEARCH)
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Send any reference, title, keyword, description, or file name to search.",
        reply_markup=cancel_keyboard(),
    )


async def run_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    service = get_archive_service(context)
    query = update.message.text.strip()
    if looks_like_reference(query):
        record = service.find_by_reference(update.effective_user.id, query)
        if record:
            reset_flow(context)
            await service.send_file(context.bot, update.effective_chat.id, record)
            await update.message.reply_text(
                format_exact_match(query, record) + "\n\n" + format_record(record),
                reply_markup=record_actions_keyboard(record.id),
            )
            return

    records = service.search(update.effective_user.id, query)

    if not records:
        await update.message.reply_text(
            "No matching files found.\nTry another keyword or upload a new file.",
            reply_markup=empty_archive_keyboard(),
        )
        return

    reset_flow(context)
    await update.message.reply_text(
        format_search_results(query, records),
        reply_markup=search_results_keyboard(records),
    )
