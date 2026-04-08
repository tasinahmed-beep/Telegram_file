from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import (
    MODE_EDIT_DESCRIPTION,
    MODE_EDIT_TITLE,
    MODE_IDLE,
    MODE_REFERENCE,
    MODE_SEARCH,
    MODE_UPLOAD_DESCRIPTION,
    MODE_UPLOAD_FILE,
    MODE_UPLOAD_TITLE,
)
from telegram_file_bot.handlers import edit, retrieve, search, upload
from telegram_file_bot.services.reference import looks_like_reference
from telegram_file_bot.state import get_mode


async def route_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    mode = get_mode(context)

    if mode == MODE_UPLOAD_TITLE:
        await upload.capture_title(update, context)
        return
    if mode == MODE_UPLOAD_DESCRIPTION:
        await upload.capture_description(update, context)
        return
    if mode == MODE_REFERENCE:
        await retrieve.lookup_reference(update, context)
        return
    if mode == MODE_SEARCH:
        await search.run_search(update, context)
        return
    if mode == MODE_EDIT_TITLE:
        await edit.capture_title(update, context)
        return
    if mode == MODE_EDIT_DESCRIPTION:
        await edit.capture_description(update, context)
        return

    if looks_like_reference(update.message.text):
        await retrieve.lookup_reference(update, context)
        return

    await search.run_search(update, context)


async def route_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    mode = get_mode(context)
    if mode in {MODE_UPLOAD_FILE, MODE_IDLE}:
        await upload.capture_upload(update, context)
        return

    if mode == MODE_UPLOAD_TITLE:
        await upload.require_text_title(update, context)
        return
    if mode == MODE_UPLOAD_DESCRIPTION:
        await upload.require_text_description(update, context)
        return
    if mode == MODE_REFERENCE:
        await update.message.reply_text("Send the reference number as text, for example `REF-000001`.")
        return
    if mode == MODE_SEARCH:
        await update.message.reply_text("Send your search keyword or reference as text.")
        return
    if mode == MODE_EDIT_TITLE:
        await update.message.reply_text("Send the new title as text.")
        return
    if mode == MODE_EDIT_DESCRIPTION:
        await update.message.reply_text("Send the new description as text.")
        return

    await upload.reject_non_file(update, context)
