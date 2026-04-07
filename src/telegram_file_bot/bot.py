from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

from telegram_file_bot.config import Settings
from telegram_file_bot.constants import (
    ACTION_CANCEL,
    ACTION_GET,
    ACTION_HELP,
    ACTION_MENU,
    ACTION_RECENT,
    ACTION_SEARCH,
    ACTION_STATS,
    ACTION_UPLOAD,
    ACTION_SKIP_DESCRIPTION,
    ACTION_SKIP_TITLE,
    MENU,
    WAITING_REFERENCE,
    WAITING_SEARCH,
    WAITING_UPLOAD_DESCRIPTION,
    WAITING_UPLOAD_FILE,
    WAITING_UPLOAD_TITLE,
)
from telegram_file_bot.handlers import common, library, retrieve, search, upload
from telegram_file_bot.services.archive import ArchiveService
from telegram_file_bot.storage.repository import FileRepository


UPLOAD_FILTER = (
    filters.Document.ALL
    | filters.PHOTO
    | filters.VIDEO
    | filters.AUDIO
    | filters.VOICE
    | filters.ANIMATION
)
TEXT_FILTER = filters.TEXT & ~filters.COMMAND


def build_application(settings: Settings) -> Application:
    repository = FileRepository(settings.db_path)
    repository.initialize()

    application = (
        Application.builder()
        .token(settings.token)
        .concurrent_updates(False)
        .build()
    )
    application.bot_data["archive_service"] = ArchiveService(repository)
    application.add_handler(_build_conversation())
    return application


def _build_conversation() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[
            CommandHandler("start", common.start_command),
            CommandHandler("help", common.show_help),
            CommandHandler("recent", library.show_recent),
            CommandHandler("stats", library.show_stats),
            CallbackQueryHandler(common.start_command, pattern=f"^{ACTION_MENU}$"),
        ],
        states={
            MENU: [
                CallbackQueryHandler(upload.begin_upload, pattern=f"^{ACTION_UPLOAD}$"),
                CallbackQueryHandler(retrieve.begin_lookup, pattern=f"^{ACTION_GET}$"),
                CallbackQueryHandler(search.begin_search, pattern=f"^{ACTION_SEARCH}$"),
                CallbackQueryHandler(library.show_recent, pattern=f"^{ACTION_RECENT}$"),
                CallbackQueryHandler(library.show_stats, pattern=f"^{ACTION_STATS}$"),
                CallbackQueryHandler(common.show_help, pattern=f"^{ACTION_HELP}$"),
                CallbackQueryHandler(common.show_record, pattern=r"^file:\d+$"),
                CallbackQueryHandler(common.open_record, pattern=r"^open:\d+$"),
            ],
            WAITING_UPLOAD_FILE: [
                MessageHandler(UPLOAD_FILTER, upload.capture_upload),
                MessageHandler(filters.ALL, upload.reject_non_file),
                CallbackQueryHandler(common.cancel_and_menu, pattern=f"^{ACTION_CANCEL}$"),
            ],
            WAITING_UPLOAD_TITLE: [
                MessageHandler(TEXT_FILTER, upload.capture_title),
                MessageHandler(filters.ALL, upload.require_text_title),
                CallbackQueryHandler(upload.skip_title, pattern=f"^{ACTION_SKIP_TITLE}$"),
                CallbackQueryHandler(common.cancel_and_menu, pattern=f"^{ACTION_CANCEL}$"),
            ],
            WAITING_UPLOAD_DESCRIPTION: [
                MessageHandler(TEXT_FILTER, upload.capture_description),
                MessageHandler(filters.ALL, upload.require_text_description),
                CallbackQueryHandler(upload.skip_description, pattern=f"^{ACTION_SKIP_DESCRIPTION}$"),
                CallbackQueryHandler(common.cancel_and_menu, pattern=f"^{ACTION_CANCEL}$"),
            ],
            WAITING_REFERENCE: [
                MessageHandler(TEXT_FILTER, retrieve.lookup_reference),
                CallbackQueryHandler(common.cancel_and_menu, pattern=f"^{ACTION_CANCEL}$"),
            ],
            WAITING_SEARCH: [
                MessageHandler(TEXT_FILTER, search.run_search),
                CallbackQueryHandler(common.cancel_and_menu, pattern=f"^{ACTION_CANCEL}$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", common.cancel_text),
            CommandHandler("start", common.start_command),
            CommandHandler("help", common.show_help),
            CommandHandler("recent", library.show_recent),
            CommandHandler("stats", library.show_stats),
            CallbackQueryHandler(common.start_command, pattern=f"^{ACTION_MENU}$"),
            CallbackQueryHandler(library.show_recent, pattern=f"^{ACTION_RECENT}$"),
            CallbackQueryHandler(library.show_stats, pattern=f"^{ACTION_STATS}$"),
            CallbackQueryHandler(common.show_record, pattern=r"^file:\d+$"),
            CallbackQueryHandler(common.open_record, pattern=r"^open:\d+$"),
        ],
        allow_reentry=True,
    )
