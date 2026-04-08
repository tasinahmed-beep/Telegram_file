from __future__ import annotations

from telegram import CallbackQuery, Message, Update
from telegram.ext import ContextTypes

from telegram_file_bot.constants import MODE_EDIT_DESCRIPTION, MODE_EDIT_TITLE
from telegram_file_bot.handlers.common import get_archive_service
from telegram_file_bot.keyboards.menu import keep_description_keyboard, keep_title_keyboard
from telegram_file_bot.keyboards.results import delete_confirmation_keyboard, record_actions_keyboard
from telegram_file_bot.models import PendingEdit
from telegram_file_bot.presenters import (
    format_delete_confirmation,
    format_deleted_message,
    format_record,
)
from telegram_file_bot.state import PENDING_EDIT_KEY, reset_flow, set_mode


async def begin_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    record_id = int(query.data.split(":")[1])
    service = get_archive_service(context)
    record = service.find_by_id(query.from_user.id, record_id)
    if not record:
        await query.edit_message_text("File record not found.")
        return

    context.user_data[PENDING_EDIT_KEY] = PendingEdit(
        record_id=record.id,
        title=record.title,
        description=record.description,
    )
    set_mode(context, MODE_EDIT_TITLE)
    await query.edit_message_text(
        "Edit File\n"
        f"Current title: {record.title}\n\n"
        "Send the new title.",
        reply_markup=keep_title_keyboard(),
    )


async def keep_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    pending = context.user_data[PENDING_EDIT_KEY]
    set_mode(context, MODE_EDIT_DESCRIPTION)
    await query.edit_message_text(
        "Title kept.\n"
        f"Current description: {pending.description or 'No description'}\n\n"
        "Send the new description.",
        reply_markup=keep_description_keyboard(),
    )


async def capture_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pending = context.user_data[PENDING_EDIT_KEY]
    pending.title = update.message.text.strip()
    set_mode(context, MODE_EDIT_DESCRIPTION)
    await update.message.reply_text(
        "Title updated.\nSend the new description.",
        reply_markup=keep_description_keyboard(),
    )


async def keep_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await _save_edit(query, context)


async def capture_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pending = context.user_data[PENDING_EDIT_KEY]
    pending.description = update.message.text.strip()
    await _save_edit(update.message, context)


async def begin_delete(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    record_id = int(query.data.split(":")[1])
    service = get_archive_service(context)
    record = service.find_by_id(query.from_user.id, record_id)
    if not record:
        await query.edit_message_text("File record not found.")
        return

    await query.edit_message_text(
        format_delete_confirmation(record),
        reply_markup=delete_confirmation_keyboard(record.id),
    )


async def confirm_delete(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    record_id = int(query.data.split(":")[1])
    service = get_archive_service(context)
    record = service.find_by_id(query.from_user.id, record_id)
    if not record:
        await query.edit_message_text("File record not found.")
        return

    service.delete_record(query.from_user.id, record.id)
    reset_flow(context)
    await query.edit_message_text(format_deleted_message(record.reference_code))


async def _save_edit(
    target: CallbackQuery | Message,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    pending = context.user_data.pop(PENDING_EDIT_KEY)
    service = get_archive_service(context)
    user_id = target.from_user.id
    record = service.update_record(
        user_id=user_id,
        record_id=pending.record_id,
        title=pending.title.strip(),
        description=pending.description.strip(),
    )
    if not record:
        await _reply(target, "File record not found.")
        return

    reset_flow(context)
    await _reply(
        target,
        "File details updated.\n" + format_record(record),
        reply_markup=record_actions_keyboard(record.id),
    )


async def _reply(
    target: CallbackQuery | Message,
    text: str,
    reply_markup=None,
) -> None:
    if isinstance(target, CallbackQuery):
        await target.edit_message_text(text, reply_markup=reply_markup)
        return

    await target.reply_text(text, reply_markup=reply_markup)
