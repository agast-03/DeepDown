import sqlite3

with sqlite3.connect('deepdown.db') as conn:
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS research_session (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            clarify_query TEXT,
            research_briefTEXT,
            research_report TEXT
        )
        """)


conn.close()
print("Database and Table created successfully")
