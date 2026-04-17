import sqlite3

DB_PATH = "monitoring.db"


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


# Initialize table on first run
with get_connection() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            type TEXT,
            status TEXT,
            details TEXT,
            timestamp TEXT
        )
    """)


def save(result):
    name = result.get("name") or result.get("city")
    r_type = result.get("type")
    status = result.get("status")
    timestamp = result.get("timestamp")  # use timestamp from main.py

    # Build readable details
    if r_type == "api":
        details = f"code={result.get('status_code')} time={result.get('response_time')}ms"

    elif r_type == "weather":
        if status == "OK":
            details = f"{result.get('temp')}°F, {result.get('condition')}"
        else:
            details = result.get("error")

    else:
        details = "N/A"

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO results (name, type, status, details, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, r_type, status, details, timestamp)
        )