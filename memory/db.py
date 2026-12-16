import sqlite3
import uuid

DB_PATH = "deepdown.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS research_session (
                session_id TEXT PRIMARY KEY,
                query TEXT NOT NULL,
                clarify_query TEXT,
                research_brief TEXT,
                research_report TEXT
            )
        """)

def create_session(query: str) -> str:
    session_id = str(uuid.uuid4())
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO research_session (session_id, query) VALUES (?, ?)",
            (session_id, query)
        )
    return session_id
