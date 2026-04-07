from telegram_file_bot.bot import build_application
from telegram_file_bot.config import load_settings
from telegram_file_bot.logging_config import configure_logging


def main() -> None:
    settings = load_settings()
    configure_logging(settings.log_level)
    application = build_application(settings)
    application.run_polling()
