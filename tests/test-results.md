# Automated Test Results Register

All automated tests below were executed directly in this workspace after final source edits. No test results are simulated or extrapolated.

## 1. Python Inventory Management System (`projects/python-inventory-system/test_inventory.py`)

Command: `python -m unittest test_inventory.py -v`  
Outcome: **9 passed, 0 failed (`Ran 9 tests in 0.386s - OK`)** — Output log: `evidence/test-outputs/python-inventory-tests.txt`

| Test ID | Component | Test Objective | Expected Result | Actual Result | Status |
| --- | --- | --- | --- | --- | --- |
| PY-01 | `InventoryService.add_item` | Create and retrieve product with normalised SKU | Code uppercased (`LAB-101`), value `245.0`, persisted | `LAB-101` stored and retrieved accurately | Pass |
| PY-02 | `InventoryService.add_item` | Reject duplicate SKU (case-insensitive) | Raises `DuplicateProductError` | `DuplicateProductError` raised | Pass |
| PY-03 | Validation helpers | Reject negative quantity, price, and reorder level | Raises `ValidationError` | `ValidationError` raised on all 3 checks | Pass |
| PY-04 | Validation helpers | Reject invalid SKU format or blank text fields | Raises `ValidationError` | `ValidationError` raised on all 3 checks | Pass |
| PY-05 | `update_item` / `adjust_stock` | Update price/name, adjust stock +/-, reject underflow | Stock updates accurately; `< 0` raises `ValidationError` | Low-stock alert triggered at 3; `-9` rejected | Pass |
| PY-06 | `delete_item` | Delete item and reject repeat lookup/delete | Raises `ProductNotFoundError` after deletion | Deleted `DEL-01`; subsequent lookup failed cleanly | Pass |
| PY-07 | Search, filter & valuation | Load 8 synthetic items, filter, search, low-stock, valuation | 2 peripherals, 3 low-stock items, expected EUR sum | Verified 8 SKUs, 3 low-stock SKUs, exact total | Pass |
| PY-08 | `export_to_csv` | Export records to UTF-8 CSV | File created with expected CSV columns & totals | `CSV-01` row verified (`total_value=79.80`) | Pass |
| PY-09 | `InventoryDatabase` | Persist records across reopened database instances | New `InventoryDatabase` instance reads saved item | `PER-01` retrieved after re-instantiation | Pass |

## 2. SQL Library Database Management System (`projects/sql-library-database/database_tests.py`)

Command: `python -m unittest database_tests.py -v`  
Outcome: **6 passed, 0 failed (`Ran 6 tests in 0.577s - OK`)** — Output log: `evidence/test-outputs/sql-library-tests.txt`

| Test ID | Component | Test Objective | Expected Result | Actual Result | Status |
| --- | --- | --- | --- | --- | --- |
| SQL-01 | `schema.sql`, `views.sql` | Verify all 6 tables and 3 views exist | 6 tables & 3 views present in `sqlite_master` | All 6 tables and 3 views verified | Pass |
| SQL-02 | Foreign keys | Confirm `PRAGMA foreign_keys = 1` & reject orphan rows | `IntegrityError` on invalid `category_id` or `member_id` | `PRAGMA` returned `1`; both invalid inserts rejected | Pass |
| SQL-03 | Constraints | Enforce `UNIQUE` ISBN & `CHECK` constraints | `IntegrityError` on invalid copy counts or dates | All 4 constraint violation cases rejected | Pass |
| SQL-04 | Views | Verify `vw_book_availability` & `vw_overdue_loans` | Book #4 `Unavailable`; 3 overdue loans with `days_overdue > 0` | Exact availability & 3 overdue loans returned | Pass |
| SQL-05 | M:N & Member summary | Verify co-authorship & zero-loan member via `LEFT JOIN` | Book #1 has 2 authors; Member #5 has 0 loans | Counts `2` and `0` verified | Pass |
| SQL-06 | Transactions | Verify atomic checkout commit and `ROLLBACK` isolation | Committed checkout decrements stock; rollback leaves count intact | Stock decremented `3 -> 2`; rollback preserved count `1` | Pass |

## 3. Portfolio Website & Student Task Manager (`tests/website/test_portfolio_playwright.py`)

Command: `python -m unittest test_portfolio_playwright.py -v` (Headless Google Chrome via Playwright)  
Outcome: **7 passed, 0 failed (`Ran 7 tests in 21.261s - OK`)** — Output log: `evidence/test-outputs/playwright-website-tests.txt`

| Test ID | Component | Test Objective | Expected Result | Actual Result | Status |
| --- | --- | --- | --- | --- | --- |
| WEB-01 | Homepage (`index.html`) | Load HTTP 200, 0 console/page errors, single `<h1>`, 7 sections, valid SVG `alt` | Status 200, 0 errors, SVG `naturalWidth > 0` | Loaded 200, 0 console/page errors, all checks passed | Pass |
| WEB-02 | Relative links | Check every internal `href`/`src` across 4 HTML pages | All relative targets resolve HTTP 200 | >20 relative URLs verified HTTP 200, 0 404s | Pass |
| WEB-03 | Theme toggle | Switch light -> dark, reload page, verify persistence | `data-theme="dark"` persists across `page.reload()` | Persisted `dark`, toggled back to `light` | Pass |
| WEB-04 | Filtering & CV UI | Filter 3 projects (`3 -> 2 -> 2 -> 1 -> 3`), toggle CV preview, verify `cv/cv.pdf` download | Accurate card counts & downloadable `cv.pdf` | All filter counts & `cv.pdf` download verified | Pass |
| WEB-05 | Responsive & mobile menu | Test `375x812`, `768x1024`, `1024x768`, `1440x900` + Escape drawer close | Zero horizontal overflow (`scrollWidth <= innerWidth`) | 0 overflow at all 4 viewports; drawer & Escape passed | Pass |
| WEB-06 | Keyboard & timing | Verify `Tab` hits `.skip-link` first and load time `< 3000ms` | `.skip-link` focused; fast DOM/load timing | `.skip-link` focused; load completed in `1144 ms` | Pass |
| JS-01 | Task Manager (`app.js`) | Validate empty title, create/edit/complete/delete tasks, XSS safety, overdue badge, search/filter, reload persistence, mobile `375x812` | All CRUD, XSS escape, `localStorage` persistence, 0 console errors | Full workflow & persistence passed with 0 console errors | Pass |

## 4. Tests Not Executed in Automated Environment

| Test ID | Component | Objective | Status | Reason / Follow-up |
| --- | --- | --- | --- | --- |
| ENV-01 | LaTeX CV (`cv/cv.tex`) | Local `pdflatex` compilation check | Compiled externally (`cv/cv.pdf` present) | No TeX compiler installed on test workstation; `cv/cv.pdf` compiled externally and verified via Playwright download check |
| ENV-02 | Lighthouse CLI | Run Google Lighthouse CLI report | Not executed | Node/Lighthouse CLI unavailable; browser `PerformanceNavigationTiming` audit recorded in `evidence/test-outputs/browser-performance-audit.json`; manual DevTools Lighthouse pending |
| ENV-03 | Live GitHub Pages | Verify live `github.io` URL after push | Not executed | Repository not yet published to GitHub (intentional per brief) |
