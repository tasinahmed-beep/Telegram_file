from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import (
    MENU,
    WAITING_UPLOAD_DESCRIPTION,
    WAITING_UPLOAD_FILE,
    WAITING_UPLOAD_TITLE,
)
from telegram_file_bot.handlers.common import get_archive_service
from telegram_file_bot.keyboards.menu import after_save_keyboard, cancel_keyboard, skip_description_keyboard, skip_title_keyboard


async def begin_upload(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Upload File\n"
        "Send the file you want to store.\n"
        "Supported: document, photo, video, audio, voice, animation.",
        reply_markup=cancel_keyboard(),
    )
    return WAITING_UPLOAD_FILE


async def capture_upload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    service = get_archive_service(context)
    try:
        pending = service.prepare_pending_upload(update.message)
    except ValueError:
        await update.message.reply_text(
            "Unsupported file type. Send a document, photo, video, audio, voice, or animation.",
            reply_markup=cancel_keyboard(),
        )
        return WAITING_UPLOAD_FILE

    context.user_data["pending_upload"] = pending
    await update.message.reply_text(
        "File received.\nNow send a title for this file.",
        reply_markup=skip_title_keyboard(),
    )
    return WAITING_UPLOAD_TITLE


async def reject_non_file(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Please send a supported file, not plain text.\n"
        "Supported: document, photo, video, audio, voice, animation.",
        reply_markup=cancel_keyboard(),
    )
    return WAITING_UPLOAD_FILE


async def capture_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    pending = context.user_data["pending_upload"]
    pending.title = update.message.text.strip()
    await update.message.reply_text(
        "Title saved.\nNow send a short description, keywords, or note for search.",
        reply_markup=skip_description_keyboard(),
    )
    return WAITING_UPLOAD_DESCRIPTION


async def require_text_title(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Send the title as text, or use the button to use the original file name.",
        reply_markup=skip_title_keyboard(),
    )
    return WAITING_UPLOAD_TITLE


async def skip_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    pending = context.user_data["pending_upload"]
    pending.title = pending.original_name
    await query.edit_message_text(
        "Title skipped.\nSend a description, keywords, or note.",
        reply_markup=skip_description_keyboard(),
    )
    return WAITING_UPLOAD_DESCRIPTION


async def capture_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    pending = context.user_data["pending_upload"]
    pending.description = update.message.text.strip()
    return await _store_pending(update, context)


async def require_text_description(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Send the description as text, or use the skip button.",
        reply_markup=skip_description_keyboard(),
    )
    return WAITING_UPLOAD_DESCRIPTION


async def skip_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    pending = context.user_data["pending_upload"]
    pending.description = ""
    return await _store_pending(update, context)


async def _store_pending(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    pending = context.user_data.pop("pending_upload")
    service = get_archive_service(context)
    user = update.effective_user
    record = service.save_pending_upload(user.id, pending)

    target = update.effective_message
    await target.reply_text(
        "File saved successfully.\n"
        f"Reference Number: {record.reference_code}\n"
        f"Title: {record.title}",
        reply_markup=after_save_keyboard(record.id),
    )
    return MENU
