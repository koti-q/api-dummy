import sqlite3


def initialize_database(path):
    connection = sqlite3.connect(path, timeout=10)

    try:
        connection.execute("PRAGMA busy_timeout = 10000")
        connection.execute("PRAGMA journal_mode = WAL")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                sum REAL NOT NULL CHECK(sum >= 0),
                user_number INTEGER NOT NULL CHECK(user_number > 0),
                status TEXT NOT NULL DEFAULT 'active'
                    CHECK(status IN ('active', 'applied', 'discarded'))
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_orders_status_date
            ON orders(status, date)
        """)

        result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()

        if not result or result[0] != "ok":
            raise RuntimeError(
                f"Database integrity check failed: {result}"
            )

    finally:
        connection.close()