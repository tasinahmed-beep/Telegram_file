from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from telegram_file_bot.config import Settings
from telegram_file_bot.constants import (
    ACTION_CANCEL,
    ACTION_GET,
    ACTION_HELP,
    ACTION_KEEP_DESCRIPTION,
    ACTION_KEEP_TITLE,
    ACTION_MENU,
    ACTION_RECENT,
    ACTION_SEARCH,
    ACTION_SKIP_DESCRIPTION,
    ACTION_SKIP_TITLE,
    ACTION_STATS,
    ACTION_UPLOAD,
)
from telegram_file_bot.handlers import common, edit, library, retrieve, router, search, upload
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

    application = Application.builder().token(settings.token).build()
    application.bot_data["archive_service"] = ArchiveService(repository)
    _register_handlers(application)
    return application


def _register_handlers(application: Application) -> None:
    application.add_handler(CommandHandler("start", common.start_command))
    application.add_handler(CommandHandler("help", common.show_help))
    application.add_handler(CommandHandler("recent", library.show_recent))
    application.add_handler(CommandHandler("stats", library.show_stats))
    application.add_handler(CommandHandler("cancel", common.cancel_text))

    application.add_handler(CallbackQueryHandler(common.start_command, pattern=f"^{ACTION_MENU}$"))
    application.add_handler(CallbackQueryHandler(upload.begin_upload, pattern=f"^{ACTION_UPLOAD}$"))
    application.add_handler(CallbackQueryHandler(retrieve.begin_lookup, pattern=f"^{ACTION_GET}$"))
    application.add_handler(CallbackQueryHandler(search.begin_search, pattern=f"^{ACTION_SEARCH}$"))
    application.add_handler(CallbackQueryHandler(library.show_recent, pattern=f"^{ACTION_RECENT}$"))
    application.add_handler(CallbackQueryHandler(library.show_stats, pattern=f"^{ACTION_STATS}$"))
    application.add_handler(CallbackQueryHandler(common.show_help, pattern=f"^{ACTION_HELP}$"))
    application.add_handler(CallbackQueryHandler(common.cancel_and_menu, pattern=f"^{ACTION_CANCEL}$"))
    application.add_handler(CallbackQueryHandler(upload.skip_title, pattern=f"^{ACTION_SKIP_TITLE}$"))
    application.add_handler(CallbackQueryHandler(upload.skip_description, pattern=f"^{ACTION_SKIP_DESCRIPTION}$"))
    application.add_handler(CallbackQueryHandler(edit.keep_title, pattern=f"^{ACTION_KEEP_TITLE}$"))
    application.add_handler(CallbackQueryHandler(edit.keep_description, pattern=f"^{ACTION_KEEP_DESCRIPTION}$"))
    application.add_handler(CallbackQueryHandler(common.show_record, pattern=r"^file:\d+$"))
    application.add_handler(CallbackQueryHandler(common.open_record, pattern=r"^open:\d+$"))
    application.add_handler(CallbackQueryHandler(edit.begin_edit, pattern=r"^edit:\d+$"))
    application.add_handler(CallbackQueryHandler(edit.begin_delete, pattern=r"^delete:\d+$"))
    application.add_handler(CallbackQueryHandler(edit.confirm_delete, pattern=r"^delete_confirm:\d+$"))

    application.add_handler(MessageHandler(UPLOAD_FILTER, router.route_media))
    application.add_handler(MessageHandler(TEXT_FILTER, router.route_text))
