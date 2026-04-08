from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import MODE_UPLOAD_DESCRIPTION, MODE_UPLOAD_FILE, MODE_UPLOAD_TITLE
from telegram_file_bot.handlers.common import get_archive_service
from telegram_file_bot.keyboards.menu import after_save_keyboard, cancel_keyboard, skip_description_keyboard, skip_title_keyboard
from telegram_file_bot.presenters import format_saved_message
from telegram_file_bot.state import PENDING_UPLOAD_KEY, reset_flow, set_mode


async def begin_upload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reset_flow(context)
    set_mode(context, MODE_UPLOAD_FILE)
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Upload File\n"
        "Send the file you want to store.\n"
        "Supported: document, photo, video, audio, voice, animation.",
        reply_markup=cancel_keyboard(),
    )


async def capture_upload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    service = get_archive_service(context)
    try:
        pending = service.prepare_pending_upload(update.message)
    except ValueError:
        await update.message.reply_text(
            "Unsupported file type. Send a document, photo, video, audio, voice, or animation.",
            reply_markup=cancel_keyboard(),
        )
        return

    context.user_data[PENDING_UPLOAD_KEY] = pending
    set_mode(context, MODE_UPLOAD_TITLE)
    await update.message.reply_text(
        "File received.\nNow send a title for this file.",
        reply_markup=skip_title_keyboard(),
    )


async def reject_non_file(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Please send a supported file, not plain text.\n"
        "Supported: document, photo, video, audio, voice, animation.",
        reply_markup=cancel_keyboard(),
    )


async def capture_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pending = context.user_data[PENDING_UPLOAD_KEY]
    pending.title = update.message.text.strip()
    set_mode(context, MODE_UPLOAD_DESCRIPTION)
    await update.message.reply_text(
        "Title saved.\nNow send a short description, keywords, or note for search.",
        reply_markup=skip_description_keyboard(),
    )


async def require_text_title(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Send the title as text, or use the button to use the original file name.",
        reply_markup=skip_title_keyboard(),
    )


async def skip_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    pending = context.user_data[PENDING_UPLOAD_KEY]
    pending.title = pending.original_name
    set_mode(context, MODE_UPLOAD_DESCRIPTION)
    await query.edit_message_text(
        "Title skipped.\nSend a description, keywords, or note.",
        reply_markup=skip_description_keyboard(),
    )


async def capture_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pending = context.user_data[PENDING_UPLOAD_KEY]
    pending.description = update.message.text.strip()
    await _store_pending(update, context)


async def require_text_description(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Send the description as text, or use the skip button.",
        reply_markup=skip_description_keyboard(),
    )


async def skip_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    pending = context.user_data[PENDING_UPLOAD_KEY]
    pending.description = ""
    await _store_pending(update, context)


async def _store_pending(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pending = context.user_data.pop(PENDING_UPLOAD_KEY)
    service = get_archive_service(context)
    user = update.effective_user
    record = service.save_pending_upload(user.id, pending)
    reset_flow(context)

    target = update.effective_message
    await target.reply_text(
        format_saved_message(record),
        reply_markup=after_save_keyboard(record.id),
    )
