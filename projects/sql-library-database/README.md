# SQL Library Database Management System

A normalised relational database system built in SQLite demonstrating 3NF schema design, explicit foreign-key enforcement, data integrity constraints, analytical SQL queries, reusable views, and atomic transaction control.

## Relational Design & Normalisation

The schema (`schema.sql`) separates entities into six tables to avoid update anomalies and repeating groups:

- `categories`: book subject categories and shelf codes.
- `authors`: author identities and metadata.
- `books`: bibliographic records, total copies, and available copy counts.
- `book_authors`: junction table resolving the many-to-many relationship between books and authors.
- `members`: registered library borrowers and account status.
- `loans`: checkout history, due dates, return dates, and loan status.

Referential integrity is enforced with `PRAGMA foreign_keys = ON;`, complemented by `CHECK`, `UNIQUE`, and `NOT NULL` constraints plus indexes on foreign keys and filter predicates.

## Files Included

| File | Purpose |
| --- | --- |
| `schema.sql` | Table definitions, constraints, and indexes |
| `views.sql` | Views for book availability, overdue loans, and member summaries |
| `sample_data.sql` | Explicitly labelled synthetic demonstration records |
| `queries.sql` | Analytical queries (`INNER JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, CTEs, subqueries) |
| `transactions.sql` | Atomic checkout, return, and `ROLLBACK` examples |
| `erd.mmd` | Mermaid entity-relationship diagram source |
| `run_demo.py` | Python runner that builds a temporary database and outputs query results |
| `database_tests.py` | Automated `unittest` integrity and query verification suite |

## Synthetic Demonstration Data Notice

All records in `sample_data.sql` (including `978-0-000-*` ISBNs, fictional authors, and `Demo Student` accounts) are **synthetic demonstration records** created strictly for educational validation. Dates in `sample_data.sql` use relative `DATE('now', ...)` offsets so active and overdue loans remain reproducible regardless of execution date.

## Running Locally (Windows PowerShell)

From `projects/sql-library-database`:

```powershell
# Execute schema, sample data, views, analytical queries, and transaction demos
python run_demo.py

# Execute automated integrity and constraint tests
python -m unittest database_tests.py -v
```

> **macOS / Linux note:** Replace `python` with `python3` if needed.
