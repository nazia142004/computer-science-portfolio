# Technical Project Explanations

This guide summarises each practical component in plain technical terms to support personal understanding, viva/interview discussion, and academic report authoring.

## 1. Portfolio Website (`index.html`, `assets/`)

- **Purpose:** Acts as the central entry point presenting student background, education at Gisma University of Applied Sciences, verified technical skills, three projects, LaTeX CV access, and contact links.
- **How `profile.js` & `main.js` interact:** `profile.js` exports `window.PORTFOLIO_PROFILE` so personal fields live in one editable location without editing HTML across dozens of elements. `main.js` reads that object on load, hydrates `[data-profile-field]` elements safely using `.textContent`, and converts `[data-profile-link]` slots into clickable `<a>` links only after placeholders are replaced.
- **Theme & Accessibility:** `data-theme` on `<html>` switches CSS custom properties defined in `assets/css/style.css` and saves `"light"` or `"dark"` in `localStorage`. Interactive controls update `aria-pressed` and `aria-expanded` attributes, while `@media (prefers-reduced-motion: reduce)` disables smooth scrolling and transitions for motion-sensitive users.

## 2. Project 1: Python Inventory Management System (`projects/python-inventory-system/`)

- **Layered separation:**
  - `database.py` isolates all SQLite queries (`InventoryDatabase`) and enforces schema rules (`UNIQUE` `product_code`, `CHECK (quantity >= 0)`, `CHECK (unit_price >= 0.0)`). Every SQL statement uses `?` placeholders to prevent SQL injection.
  - `inventory.py` enforces business validation (`InventoryService`): normalising codes to uppercase, rejecting non-integer or negative values, preventing stock from going negative on issues (`adjust_stock`), computing aggregate valuation, and writing UTF-8 CSV exports.
  - `seed_data.py` supplies eight explicitly labelled synthetic demonstration records (`SYN-LAP-001` through `SYN-PER-008`) without claiming real-world commercial data.
  - `main.py` provides an interactive menu loop as well as a deterministic `--demo` flag for repeatable verification.
- **Bug discovered & fixed during testing:** On Windows, `sqlite3.connect(...)` used as a `with` context manager commits/rolls back transactions but leaves the underlying file handle open until garbage collection, blocking `TemporaryDirectory.cleanup()` in `test_inventory.py`. Routing `initialize_schema()` through `self.connect()` (which calls `conn.close()` in `finally`) resolved the Windows file lock cleanly.

## 3. Project 2: SQL Library Database Management System (`projects/sql-library-database/`)

- **3NF Schema (`schema.sql`):**
  - Splits repeating categories (`categories`) and many-to-many authorship (`authors` + `book_authors`) out of `books`, while linking `members` and `books` through `loans`.
  - Explicitly runs `PRAGMA foreign_keys = ON;` because SQLite disables foreign-key enforcement by default.
  - Enforces invariants such as `available_copies <= total_copies`, `DATE(due_date) >= DATE(loan_date)`, and `(status = 'borrowed' AND return_date IS NULL) OR (status = 'returned' AND return_date IS NOT NULL)`.
- **Analytical Queries & Transactions:** `queries.sql` demonstrates `INNER JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, `GROUP_CONCAT`, CTEs (`WITH member_activity AS ...`), subqueries, and reusable views (`views.sql`). `transactions.sql` shows atomic checkout/return blocks and `ROLLBACK` protection.
- **Bug discovered & fixed during testing:** `run_demo.py` initially split SQL statements naively on `";"`, which broke `GROUP_CONCAT(a.full_name, '; ')`. Replacing that parser with Python's built-in `sqlite3.complete_statement()` resolved literal semicolon handling cleanly.

## 4. Project 3: Interactive Student Task Management Application (`projects/student-task-manager/`)

- **Client-Side State & Rendering:** `app.js` maintains an array of task objects persisted to `localStorage` under `cs_portfolio_student_tasks_v1`. Every task card is built via `document.createElement()` and `.textContent`, preventing XSS even if a user enters `<script>` tags inside task titles or notes.
- **Overdue & Progress Calculation:** `isOverdue(task)` compares `!task.completed && task.deadline < getTodayIsoDate()`. KPI counters and the accessible `role="progressbar"` update after every mutation.
- **Bug discovered & fixed during testing:** Playwright caught a 404 console error when Chrome requested `/favicon.ico` on `projects/student-task-manager/index.html`; adding `<link rel="icon" href="../../assets/icons/favicon.svg">` eliminated the 404 completely.
