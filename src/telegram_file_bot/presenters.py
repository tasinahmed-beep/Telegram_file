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
        "Use the buttons below to upload files, search your archive, check recent items, or open a file by reference."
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
        "My Stats: See how many files you have stored by type."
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
