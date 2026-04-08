from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from telegram_file_bot.constants import ACTION_CANCEL, ACTION_MENU, ACTION_RECENT, ACTION_SEARCH, ACTION_UPLOAD
from telegram_file_bot.models import StoredFile


def search_results_keyboard(records: list[StoredFile]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                record.reference_code,
                callback_data=f"file:{record.id}",
            ),
            InlineKeyboardButton(record.title[:18], callback_data=f"open:{record.id}"),
        ]
        for record in records
    ]
    rows.append(
        [
            InlineKeyboardButton("Search Again", callback_data=ACTION_SEARCH),
            InlineKeyboardButton("Main Menu", callback_data=ACTION_MENU),
        ]
    )
    return InlineKeyboardMarkup(rows)


def record_actions_keyboard(record_id: int) -> InlineKeyboardMarkup:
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
            [
                InlineKeyboardButton("Search Files", callback_data=ACTION_SEARCH),
                InlineKeyboardButton("Main Menu", callback_data=ACTION_MENU),
            ],
        ]
    )


def empty_archive_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Upload File", callback_data=ACTION_UPLOAD),
                InlineKeyboardButton("Main Menu", callback_data=ACTION_MENU),
            ]
        ]
    )


def delete_confirmation_keyboard(record_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Yes, Delete", callback_data=f"delete_confirm:{record_id}"),
                InlineKeyboardButton("Keep It", callback_data=f"file:{record_id}"),
            ],
            [InlineKeyboardButton("Cancel", callback_data=ACTION_CANCEL)],
        ]
    )
