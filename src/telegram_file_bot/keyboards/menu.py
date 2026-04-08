from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from telegram_file_bot.constants import (
    ACTION_CANCEL,
    ACTION_GET,
    ACTION_HELP,
    ACTION_KEEP_DESCRIPTION,
    ACTION_KEEP_TITLE,
    ACTION_MENU,
    ACTION_RECENT,
    ACTION_SEARCH,
    ACTION_STATS,
    ACTION_UPLOAD,
    ACTION_SKIP_DESCRIPTION,
    ACTION_SKIP_TITLE,
)


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Upload File", callback_data=ACTION_UPLOAD),
                InlineKeyboardButton("Search Files", callback_data=ACTION_SEARCH),
            ],
            [
                InlineKeyboardButton("Get By Ref", callback_data=ACTION_GET),
                InlineKeyboardButton("Recent Files", callback_data=ACTION_RECENT),
            ],
            [
                InlineKeyboardButton("My Stats", callback_data=ACTION_STATS),
                InlineKeyboardButton("Help", callback_data=ACTION_HELP),
            ],
        ]
    )


def cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("Back To Menu", callback_data=ACTION_CANCEL)]]
    )


def skip_title_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Use File Name", callback_data=ACTION_SKIP_TITLE)],
            [InlineKeyboardButton("Cancel", callback_data=ACTION_CANCEL)],
        ]
    )


def skip_description_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Skip Description", callback_data=ACTION_SKIP_DESCRIPTION)],
            [InlineKeyboardButton("Cancel", callback_data=ACTION_CANCEL)],
        ]
    )


def keep_title_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Keep Current Title", callback_data=ACTION_KEEP_TITLE)],
            [InlineKeyboardButton("Cancel", callback_data=ACTION_CANCEL)],
        ]
    )


def keep_description_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Keep Current Description", callback_data=ACTION_KEEP_DESCRIPTION)],
            [InlineKeyboardButton("Cancel", callback_data=ACTION_CANCEL)],
        ]
    )


def after_save_keyboard(record_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Open File", callback_data=f"open:{record_id}"),
                InlineKeyboardButton("Edit", callback_data=f"edit:{record_id}"),
            ],
            [
                InlineKeyboardButton("Delete", callback_data=f"delete:{record_id}"),
                InlineKeyboardButton("Recent Files", callback_data=ACTION_RECENT),
            ],
            [InlineKeyboardButton("Main Menu", callback_data=ACTION_MENU)],
        ]
    )
