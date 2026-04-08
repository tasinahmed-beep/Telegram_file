from telegram_file_bot.bot import build_application
from telegram_file_bot.config import load_settings
from telegram_file_bot.logging_config import configure_logging


def main() -> None:
    settings = load_settings()
    configure_logging(settings.log_level)
    application = build_application(settings)
    if settings.run_mode == "webhook":
        application.run_webhook(
            listen=settings.webhook_listen,
            port=settings.webhook_port,
            url_path=settings.webhook_path,
            webhook_url=f"{settings.webhook_base_url}/{settings.webhook_path}",
            secret_token=settings.webhook_secret_token or None,
            drop_pending_updates=True,
        )
        return

    application.run_polling(drop_pending_updates=True)
