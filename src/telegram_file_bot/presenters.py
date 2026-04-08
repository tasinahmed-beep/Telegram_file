from __future__ import annotations

from telegram_file_bot.models import StoredFile, UserStats


def build_home_text(first_name: str, stats: UserStats) -> str:
    if stats.total_files == 0:
        archive_line = "Your archive is empty. Upload your first file to get a reference number."
    else:
        archive_line = (
            f"Stored files: {stats.total_files}\n"
            f"Latest reference: {stats.latest_reference or 'N/A'}"
        )

    return (
        f"Archive Center\n"
        f"Hello, {first_name}.\n\n"
        f"{archive_line}\n\n"
        "Use the buttons below to upload files, search your archive, check recent items, open by reference, or manage saved records."
    )


def format_record(record: StoredFile) -> str:
    description = record.description or "No description"
    media_type = record.media_type.replace("-", " ").title()
    created_at = record.created_at.strftime("%Y-%m-%d %H:%M")
    return (
        f"File Details\n"
        f"Reference: {record.reference_code}\n"
        f"Title: {record.title}\n"
        f"Name: {record.original_name}\n"
        f"Type: {media_type}\n"
        f"Saved: {created_at}\n"
        f"Description: {description}"
    )


def format_help_text() -> str:
    return (
        "How To Use\n"
        "Upload File: Save a file and get a reference number.\n"
        "Get By Ref: Open a file when you know the exact reference.\n"
        "Search Files: Find files by reference, title, description, or file name.\n"
        "Recent Files: Browse your latest saved files.\n"
        "My Stats: See how many files you have stored by type.\n"
        "Tip: You can also send a reference code directly in chat to fetch the file."
    )


def format_search_results(query: str, records: list[StoredFile]) -> str:
    lines = [f"{record.reference_code} | {record.title}" for record in records]
    return (
        f"Search Results\n"
        f"Query: {query.strip()}\n"
        f"Matches: {len(records)}\n\n"
        + "\n".join(lines)
    )


def format_recent_records(records: list[StoredFile]) -> str:
    lines = [f"{record.reference_code} | {record.title}" for record in records]
    return "Recent Files\n" + "\n".join(lines)


def format_stats(stats: UserStats) -> str:
    if stats.total_files == 0:
        return "My Archive Stats\nNo files stored yet."

    media_lines = [
        f"{media_type.replace('-', ' ').title()}: {total}"
        for media_type, total in stats.media_counts.items()
    ]
    return (
        "My Archive Stats\n"
        f"Total files: {stats.total_files}\n"
        f"Latest reference: {stats.latest_reference or 'N/A'}\n\n"
        "By type:\n"
        + "\n".join(media_lines)
    )


def format_saved_message(record: StoredFile) -> str:
    return (
        "File saved successfully.\n"
        f"Reference Number: {record.reference_code}\n"
        f"Title: {record.title}\n"
        "Use Open File to verify it immediately."
    )


def format_exact_match(query: str, record: StoredFile) -> str:
    return (
        f"Exact match found for {query.strip()}.\n"
        f"Delivered {record.reference_code}."
    )


def format_delete_confirmation(record: StoredFile) -> str:
    return (
        "Delete File\n"
        f"Reference: {record.reference_code}\n"
        f"Title: {record.title}\n\n"
        "This removes the record from your archive. The original Telegram message stays in chat history."
    )


def format_deleted_message(reference_code: str) -> str:
    return f"Deleted archive record {reference_code}."
