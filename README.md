# Telegram File Archive Bot

A structured Python Telegram bot that:

- saves uploaded files with a generated reference number
- returns a file when a reference number is provided
- searches files by reference, title, description, or original file name
- edits saved title/description metadata
- deletes archive records
- uses inline keyboards for the main user flows

## Features

- upload document, photo, video, audio, voice note, or animation
- auto-generate reference numbers like `REF-000001`
- store file metadata in SQLite
- return files using Telegram's message copy API
- search and browse matching files from inline buttons
- run in polling or webhook mode

## Project Structure

```text
src/telegram_file_bot/
  handlers/        Telegram conversation handlers
  keyboards/       Inline keyboard builders
  services/        Business logic
  storage/         SQLite schema and repository
```

## Setup

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -e .
```

3. Copy `.env.example` to `.env` and set your bot token.
4. Start the bot:

```bash
python run.py
```

Or:

```bash
telegram-file-bot
```

## Bot Flow

1. Press `Upload File`
2. Send a file
3. Send a title
4. Send a description or skip it
5. The bot stores the file and returns a reference number

To retrieve a file later:

1. Press `Get By Ref`
2. Send the reference number
3. The bot sends the stored file back

To search:

1. Press `Search Files`
2. Send any keyword, file name, or reference number
3. The bot shows matching files with inline buttons

You can also send a reference code directly in chat to fetch the file.

## Webhook Mode

Set these environment variables when deploying behind a public HTTPS URL:

```text
BOT_RUN_MODE=webhook
WEBHOOK_BASE_URL=https://your-public-domain
WEBHOOK_PATH=telegram
WEBHOOK_PORT=8080
WEBHOOK_SECRET_TOKEN=change-me
```

For local development, keep:

```text
BOT_RUN_MODE=polling
```

## Notes

- The bot stores file metadata in SQLite, not the binary file itself.
- Retrieval works by copying the original Telegram message.
- Records are isolated per Telegram user ID.
