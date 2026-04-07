SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS stored_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    reference_code TEXT UNIQUE,
    chat_id INTEGER NOT NULL,
    message_id INTEGER NOT NULL,
    media_type TEXT NOT NULL,
    original_name TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_stored_files_user_ref
    ON stored_files(user_id, reference_code);

CREATE INDEX IF NOT EXISTS idx_stored_files_user_title
    ON stored_files(user_id, title);

CREATE INDEX IF NOT EXISTS idx_stored_files_user_name
    ON stored_files(user_id, original_name);
"""
