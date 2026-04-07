from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from telegram_file_bot.constants import MENU
from telegram_file_bot.keyboards.menu import cancel_keyboard, main_menu_keyboard
from telegram_file_bot.keyboards.results import record_actions_keyboard
from telegram_file_bot.presenters import build_home_text, format_help_text, format_record
from telegram_file_bot.services.archive import ArchiveService


def get_archive_service(context: ContextTypes.DEFAULT_TYPE) -> ArchiveService:
    return context.application.bot_data["archive_service"]


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("pending_upload", None)
    service = get_archive_service(context)
    user = update.effective_user
    stats = service.user_stats(user.id)
    text = build_home_text(user.first_name or "there", stats)
    if update.message:
        await update.message.reply_text(text, reply_markup=main_menu_keyboard())
    elif update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text, reply_markup=main_menu_keyboard())
    return MENU


async def show_help(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            format_help_text(),
            reply_markup=main_menu_keyboard(),
        )
    else:
        await update.message.reply_text(
            format_help_text(),
            reply_markup=main_menu_keyboard(),
        )
    return MENU


async def cancel_and_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.callback_query:
        await update.callback_query.answer("Cancelled")
    context.user_data.pop("pending_upload", None)
    return await start_command(update, context)


async def cancel_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("pending_upload", None)
    await update.message.reply_text(
        "Current action cancelled.",
        reply_markup=main_menu_keyboard(),
    )
    return MENU


async def show_record(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    record_id = int(query.data.split(":")[1])
    service = get_archive_service(context)
    record = service.find_by_id(query.from_user.id, record_id)
    if not record:
        await query.edit_message_text("File record not found.", reply_markup=cancel_keyboard())
        return MENU

    await query.edit_message_text(
        format_record(record),
        reply_markup=record_actions_keyboard(record.id),
    )
    return MENU


async def open_record(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    record_id = int(query.data.split(":")[1])
    service = get_archive_service(context)
    record = service.find_by_id(query.from_user.id, record_id)
    if not record:
        await query.message.reply_text("File record not found.", reply_markup=cancel_keyboard())
        return MENU

    await service.send_file(context.bot, query.message.chat_id, record)
    await query.message.reply_text(
        f"Delivered {record.reference_code}.",
        reply_markup=record_actions_keyboard(record.id),
    )
    return MENU
