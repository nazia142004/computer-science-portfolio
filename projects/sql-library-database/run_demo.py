"""Execution runner for the SQL Library Database Management System.

Creates an isolated SQLite database, executes schema.sql, views.sql,
sample_data.sql, queries.sql, and transactions.sql, and prints formatted
query results for verification and documentation.
"""

from __future__ import annotations

import sqlite3
import tempfile
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def read_sql(filename: str) -> str:
    return (BASE_DIR / filename).read_text(encoding="utf-8")


def print_table(title: str, headers: list[str], rows: list[sqlite3.Row]) -> None:
    print(f"\n=== {title} ===")
    if not rows:
        print("(0 rows returned)")
        return

    widths = [len(h) for h in headers]
    str_rows: list[list[str]] = []
    for row in rows:
        formatted = [str(row[h]) if row[h] is not None else "NULL" for h in headers]
        str_rows.append(formatted)
        for idx, val in enumerate(formatted):
            widths[idx] = max(widths[idx], len(val))

    header_line = " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    divider = "-+-".join("-" * w for w in widths)
    print(header_line)
    print(divider)
    for r in str_rows:
        print(" | ".join(r[i].ljust(widths[i]) for i in range(len(headers))))


def split_sql_statements(sql_text: str) -> list[str]:
    """Split a SQL script into complete statements using sqlite3.complete_statement."""
    statements: list[str] = []
    buffer: list[str] = []
    for line in sql_text.splitlines():
        if not buffer and (not line.strip() or line.strip().startswith("--")):
            continue
        buffer.append(line)
        candidate = "\n".join(buffer)
        if sqlite3.complete_statement(candidate):
            cleaned = candidate.strip()
            if cleaned:
                statements.append(cleaned)
            buffer.clear()
    if buffer:
        remainder = "\n".join(buffer).strip()
        if remainder:
            statements.append(remainder)
    return statements


def run_demo() -> None:
    print("====================================================================")
    print(" SQL Library Database Management System - Demonstration Run")
    print(" Note: All books, authors, members & loans are synthetic demo data.")
    print("====================================================================")

    with tempfile.TemporaryDirectory() as tmp_dir:
        db_path = Path(tmp_dir) / "library_demo.db"
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            fk_status = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
            print(f"PRAGMA foreign_keys status: {fk_status} (Enabled)")

            conn.executescript(read_sql("schema.sql"))
            conn.executescript(read_sql("views.sql"))
            conn.executescript(read_sql("sample_data.sql"))
            print("Loaded schema.sql, views.sql, and sample_data.sql successfully.")

            query_titles = [
                "Q1: Books, Categories, and Co-Authors (INNER JOIN + GROUP_CONCAT)",
                "Q2: Book Availability Analysis (vw_book_availability)",
                "Q3: Overdue Book Identification (vw_overdue_loans)",
                "Q4: Most Frequently Borrowed Books (LEFT JOIN + GROUP BY + HAVING)",
                "Q5: Member Borrowing History (CTE + LEFT JOIN)",
                "Q6: Above-Average Category Utilisation (Subquery + HAVING)",
            ]

            statements = split_sql_statements(read_sql("queries.sql"))
            for idx, stmt in enumerate(statements):
                cursor = conn.execute(stmt)
                rows = cursor.fetchall()
                headers = [col[0] for col in cursor.description] if cursor.description else []
                title = query_titles[idx] if idx < len(query_titles) else f"Query {idx + 1}"
                print_table(title, headers, rows)

            # Demonstrate transaction management
            print("\n=== Transaction Demonstration (transactions.sql) ===")
            before_avail = conn.execute(
                "SELECT available_copies FROM books WHERE book_id = 5"
            ).fetchone()[0]
            print(f"Before checkout transaction - Book #5 available_copies: {before_avail}")

            conn.executescript(read_sql("transactions.sql"))

            after_avail = conn.execute(
                "SELECT available_copies FROM books WHERE book_id = 5"
            ).fetchone()[0]
            book4_avail = conn.execute(
                "SELECT available_copies FROM books WHERE book_id = 4"
            ).fetchone()[0]
            print(
                f"After checkout + return + rollback demo - "
                f"Book #5 available_copies: {after_avail}, Book #4 available_copies: {book4_avail}"
            )
        finally:
            conn.close()


if __name__ == "__main__":
    run_demo()
