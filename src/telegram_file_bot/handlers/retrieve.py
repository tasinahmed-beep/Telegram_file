from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import MENU, WAITING_REFERENCE
from telegram_file_bot.handlers.common import format_record, get_archive_service
from telegram_file_bot.keyboards.menu import cancel_keyboard
from telegram_file_bot.keyboards.results import empty_archive_keyboard, record_actions_keyboard
from telegram_file_bot.services.reference import normalize_reference


async def begin_lookup(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Send the reference number, for example `REF-000001`.",
        reply_markup=cancel_keyboard(),
    )
    return WAITING_REFERENCE


async def lookup_reference(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    reference_code = normalize_reference(update.message.text)
    service = get_archive_service(context)
    record = service.find_by_reference(update.effective_user.id, reference_code)

    if not record:
        await update.message.reply_text(
            "No file found for that reference number.\nTry search or browse your recent files.",
            reply_markup=empty_archive_keyboard(),
        )
        return WAITING_REFERENCE

    await service.send_file(context.bot, update.effective_chat.id, record)
    await update.message.reply_text(
        format_record(record),
        reply_markup=record_actions_keyboard(record.id),
    )
    return MENU
