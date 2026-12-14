import sqlite3
from datetime import datetime, timezone


class Database:
    def __init__(self, path):
        self.path = path

    def connect(self):
        db = sqlite3.connect(
            self.path,
            timeout=10
        )

        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout = 10000")

        return db

    @staticmethod
    def _format_order(row):
        if row is None:
            return None

        return {
            "id": row["id"],
            "date": row["date"],
            "sum": row["sum"],
            "user_number": row["user_number"],
            "status": row["status"]
        }

    def add_order(self, order_sum, user_number):
        created_at = datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds")

        with self.connect() as db:
            cursor = db.execute(
                """
                INSERT INTO orders (
                    date,
                    sum,
                    user_number,
                    status
                )
                VALUES (?, ?, ?, 'active')
                """,
                (created_at, order_sum, user_number)
            )

            row = db.execute(
                "SELECT * FROM orders WHERE id = ?",
                (cursor.lastrowid,)
            ).fetchone()

            return self._format_order(row)

    def get_active_orders(self):
        with self.connect() as db:
            rows = db.execute(
                """
                SELECT *
                FROM orders
                WHERE status = 'active'
                ORDER BY date DESC, id DESC
                """
            ).fetchall()

            return [
                self._format_order(row)
                for row in rows
            ]

    def set_status(self, order_id, status):
        with self.connect() as db:
            cursor = db.execute(
                """
                UPDATE orders
                SET status = ?
                WHERE id = ?
                AND status = 'active'
                """,
                (status, order_id)
            )
            return cursor.rowcount > 0
        
    def delete_order(self, order_id):
        with self.connect() as db:
            cursor = db.execute(
                """
                DELETE FROM orders
                WHERE id = ?
                """,
                (order_id,)
            )
            return cursor.rowcount > 0