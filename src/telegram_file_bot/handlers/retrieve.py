from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import MODE_REFERENCE
from telegram_file_bot.handlers.common import format_record, get_archive_service
from telegram_file_bot.keyboards.menu import cancel_keyboard
from telegram_file_bot.keyboards.results import empty_archive_keyboard, record_actions_keyboard, search_results_keyboard
from telegram_file_bot.presenters import format_exact_match
from telegram_file_bot.services.reference import normalize_reference
from telegram_file_bot.state import reset_flow, set_mode


async def begin_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    set_mode(context, MODE_REFERENCE)
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Send the reference number, for example `REF-000001`.",
        reply_markup=cancel_keyboard(),
    )


async def lookup_reference(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reference_code = normalize_reference(update.message.text)
    service = get_archive_service(context)
    record = service.find_by_reference(update.effective_user.id, reference_code)

    if not record:
        similar = service.search(update.effective_user.id, reference_code)
        await update.message.reply_text(
            (
                "No exact file found for that reference number.\n"
                "Try search or browse your recent files."
            ),
            reply_markup=search_results_keyboard(similar) if similar else empty_archive_keyboard(),
        )
        return

    reset_flow(context)
    await service.send_file(context.bot, update.effective_chat.id, record)
    await update.message.reply_text(
        format_exact_match(reference_code, record) + "\n\n" + format_record(record),
        reply_markup=record_actions_keyboard(record.id),
    )
