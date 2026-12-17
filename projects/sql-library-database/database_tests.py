"""Automated integrity and query verification tests for the SQL Library Database."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def read_sql(filename: str) -> str:
    return (BASE_DIR / filename).read_text(encoding="utf-8")


class TestLibraryDatabase(unittest.TestCase):
    """Tests schema constraints, foreign keys, views, queries, and transactions."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp_dir.name) / "test_library.db"
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.conn.executescript(read_sql("schema.sql"))
        self.conn.executescript(read_sql("views.sql"))
        self.conn.executescript(read_sql("sample_data.sql"))

    def tearDown(self) -> None:
        self.conn.close()
        self._tmp_dir.cleanup()

    def test_schema_tables_and_views_exist(self) -> None:
        tables = {
            row["name"]
            for row in self.conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        expected_tables = {
            "authors",
            "categories",
            "books",
            "book_authors",
            "members",
            "loans",
        }
        self.assertTrue(expected_tables.issubset(tables))

        views = {
            row["name"]
            for row in self.conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'view'"
            ).fetchall()
        }
        self.assertEqual(
            views,
            {"vw_book_availability", "vw_overdue_loans", "vw_member_loan_summary"},
        )

    def test_foreign_key_enforcement(self) -> None:
        fk_enabled = self.conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        self.assertEqual(fk_enabled, 1)

        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(
                """
                INSERT INTO books (isbn, title, category_id, publication_year, total_copies, available_copies)
                VALUES ('978-0-000-99999-1', 'Invalid Category Book', 999, 2024, 2, 2)
                """
            )

        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(
                """
                INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
                VALUES (1, 999, DATE('now'), DATE('now', '+7 days'), NULL, 'borrowed')
                """
            )

    def test_unique_and_check_constraints(self) -> None:
        # Duplicate ISBN rejected
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(
                """
                INSERT INTO books (isbn, title, category_id, publication_year, total_copies, available_copies)
                VALUES ('978-0-000-00101-1', 'Duplicate ISBN', 1, 2024, 2, 2)
                """
            )

        # available_copies > total_copies rejected
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(
                """
                INSERT INTO books (isbn, title, category_id, publication_year, total_copies, available_copies)
                VALUES ('978-0-000-88888-1', 'Invalid Copy Count', 1, 2024, 2, 5)
                """
            )

        # due_date < loan_date rejected
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(
                """
                INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
                VALUES (5, 5, '2026-05-10', '2026-05-01', NULL, 'borrowed')
                """
            )

        # returned status without return_date rejected
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(
                """
                INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
                VALUES (5, 5, '2026-05-01', '2026-05-14', NULL, 'returned')
                """
            )

    def test_availability_and_overdue_views(self) -> None:
        avail_rows = self.conn.execute(
            "SELECT * FROM vw_book_availability WHERE book_id = 4"
        ).fetchall()
        self.assertEqual(len(avail_rows), 1)
        self.assertEqual(avail_rows[0]["available_copies"], 0)
        self.assertEqual(avail_rows[0]["availability_status"], "Unavailable")

        overdue_rows = self.conn.execute(
            "SELECT * FROM vw_overdue_loans ORDER BY loan_id ASC"
        ).fetchall()
        self.assertEqual(len(overdue_rows), 3)
        self.assertTrue(all(row["days_overdue"] > 0 for row in overdue_rows))

    def test_many_to_many_and_queries(self) -> None:
        coauthored = self.conn.execute(
            """
            SELECT COUNT(*) AS author_count
            FROM book_authors
            WHERE book_id = 1
            """
        ).fetchone()
        self.assertEqual(coauthored["author_count"], 2)

        # Verify member 5 has 0 loans in initial seed data via vw_member_loan_summary
        m5 = self.conn.execute(
            "SELECT total_loans FROM vw_member_loan_summary WHERE member_id = 5"
        ).fetchone()
        self.assertEqual(m5["total_loans"], 0)

    def test_transaction_commit_and_rollback(self) -> None:
        # Checkout transaction for book_id=5 (starts at 3 copies)
        self.conn.execute("BEGIN")
        self.conn.execute(
            """
            INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
            VALUES (5, 5, DATE('now'), DATE('now', '+14 days'), NULL, 'borrowed')
            """
        )
        self.conn.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = 5"
        )
        self.conn.commit()

        after_checkout = self.conn.execute(
            "SELECT available_copies FROM books WHERE book_id = 5"
        ).fetchone()["available_copies"]
        self.assertEqual(after_checkout, 2)

        # Rollback prevents partial state change
        self.conn.execute("BEGIN")
        self.conn.execute(
            """
            INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
            VALUES (5, 3, DATE('now'), DATE('now', '+14 days'), NULL, 'borrowed')
            """
        )
        self.conn.rollback()

        after_rollback = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM loans WHERE book_id = 5"
        ).fetchone()["cnt"]
        self.assertEqual(after_rollback, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
