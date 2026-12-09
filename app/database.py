"""SQLite persistence for indexed chunks and chat history."""
import sqlite3
from pathlib import Path
from app.config import DB_PATH

def _connect(db_path=None):
    path = Path(db_path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database(db_path=None):
    with _connect(db_path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            page INTEGER,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_chunks_source ON chunks(source);
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            sources TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)

def replace_chunks(chunks, db_path=None):
    initialize_database(db_path)
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM chunks")
        conn.executemany(
            "INSERT INTO chunks(source,page,chunk_index,text) VALUES(?,?,?,?)",
            [(c.source, c.page, c.chunk_index, c.text) for c in chunks]
        )
    return len(chunks)

def load_chunks(db_path=None):
    initialize_database(db_path)
    from app.chunker import TextChunk
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT source,page,chunk_index,text FROM chunks ORDER BY id").fetchall()
    return [TextChunk(row["text"], row["source"], row["page"], row["chunk_index"]) for row in rows]

def save_chat(question, answer, sources="", db_path=None):
    initialize_database(db_path)
    with _connect(db_path) as conn:
        conn.execute("INSERT INTO chat_history(question,answer,sources) VALUES(?,?,?)",
                     (question, answer, sources))

def recent_chats(limit=20, db_path=None):
    initialize_database(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT question,answer,sources,created_at FROM chat_history ORDER BY id DESC LIMIT ?",
            (max(1, int(limit)),)
        ).fetchall()
    return [dict(row) for row in rows]
