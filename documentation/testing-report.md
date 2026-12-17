# Testing and Technical Evaluation Report

## 1. Testing Strategy

Each component was evaluated using isolated automated verification alongside real execution runs:

1. **Python Unit Testing (`unittest`):** Runs against temporary SQLite databases created with `tempfile.TemporaryDirectory()` so normal application data is never touched.
2. **SQLite Relational Integrity Testing:** Explicitly checks `PRAGMA foreign_keys = ON`, schema objects, `UNIQUE`/`CHECK` rejection, views, joins, CTEs, and transaction rollback.
3. **End-to-End Browser Testing (Playwright + Headless Chrome):** Serves the repository over local HTTP (`http.server`) and tests DOM behaviour, theme persistence, project filtering, responsive layout across four viewports, keyboard navigation, relative links, and the full Student Task Manager lifecycle.

## 2. Defects Found and Resolved During Testing

| Defect Observed | Root Cause | Resolution Applied | Verification After Fix |
| --- | --- | --- | --- |
| Windows `PermissionError: [WinError 32]` during `test_inventory.py` `tearDown()` | `sqlite3.connect()` inside `initialize_schema()` used Python's `with conn:` transaction manager without closing the connection handle | Routed `initialize_schema()` through `self.connect()` so `conn.close()` always runs in `finally` | All 9 tests in `test_inventory.py` passed (`0.386s`) |
| `run_demo.py` failed with `sqlite3.OperationalError: unrecognized token: "'"` | Naive `split(";")` split inside string literal `GROUP_CONCAT(a.full_name, '; ')` | Replaced splitter with Python's `sqlite3.complete_statement()` parser | `run_demo.py` executed Q1&ndash;Q6 and transactions cleanly |
| Playwright `test_07` caught a browser 404 console error on `student-task-manager/index.html` | Missing `<link rel="icon">` caused Chrome to request nonexistent `/favicon.ico` | Added `<link rel="icon" type="image/svg+xml" href="../../assets/icons/favicon.svg">` | `test_07` passed with `0` console errors |
| Mobile `375x812` hero eyebrow badge wrapped into two awkward flex columns | `.hero-eyebrow` used `inline-flex` instead of `inline-block`, and mobile header buttons lacked `white-space: nowrap` | Switched `.hero-eyebrow` to `inline-block` and added `white-space: nowrap` on `.theme-btn` and `.menu-toggle` | Re-captured `13-mobile-responsive-website.png` and verified clean layout |

## 3. Measured Performance & Quality Evaluation (`evidence/test-outputs/browser-performance-audit.json`)

Measured directly in headless Google Chrome (1440&times;900 viewport, local HTTP server):

- **DOMContentLoaded:** `1144 ms`
- **Load Event End:** `1144 ms`
- **Total Resource Transfer Size:** `34,372 bytes` (`~33.6 KB`) across 5 requests:
  - `style.css`: `15,163 bytes` (`37 ms`)
  - `main.js`: `13,238 bytes` (`142 ms`)
  - `hero-illustration.svg`: `3,900 bytes` (`85 ms`)
  - `profile.js`: `1,290 bytes` (`65 ms`)
  - `favicon.svg`: `781 bytes` (`21 ms`)
- **Structural Checks:** `h1Count = 1`, `imageCount = 1`, `imagesMissingAlt = 0`, `skipLinkCount = 1`, `consoleErrorCount = 0`.

### Evaluation Limitations

- Local loopback latency (`127.0.0.1`) is lower than remote CDN latency once deployed to GitHub Pages, though the `34.4 KB` total asset footprint ensures minimal network transfer overhead.
- Automated Playwright checks do not replace manual screen-reader evaluation or Chrome DevTools Lighthouse scoring (Lighthouse CLI was unavailable because Node.js is not installed on this workstation).

For the complete tabular test register, see [tests/test-results.md](../tests/test-results.md).
