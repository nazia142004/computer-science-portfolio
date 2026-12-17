# Computer Science Portfolio & Technical Projects

A static, GitHub Pages-compatible Computer Science portfolio developed for the **B201 Computer Science Lab Individual Project** at **Gisma University of Applied Sciences**, presenting technical competencies for a working student role.

## Portfolio Objectives & Main Features

- **Responsive Portfolio Hub (`index.html`):** Navy, white, and blue design system with CSS custom properties, persistent light/dark mode (`localStorage`), sticky navigation with active section highlighting, accessible mobile drawer, skip-to-content link, and reduced-motion support.
- **Interactive Project Filtering:** Filterable project showcase (`All`, `Python`, `SQL & SQLite`, `Web / JavaScript`) with direct links to documentation, source files, and live browser demos.
- **Centralised Personalisation (`assets/js/profile.js`):** Clean placeholder configuration keeping private identifiers (such as Student ID) out of public files, while activating `mailto:`, copy-email, GitHub, and LinkedIn links automatically once configured.
- **Three Verified Technical Projects:**
  1. **Python Inventory Management System** (`projects/python-inventory-system/`) — Modular CLI + SQLite stock system with validation, low-stock detection, valuation, CSV export, and 9 `unittest` cases.
  2. **SQL Library Database Management System** (`projects/sql-library-database/`) — 3NF 6-table SQLite schema (`PRAGMA foreign_keys = ON`), analytical queries, views, atomic transactions, Mermaid ERD, and 6 integrity tests.
  3. **Interactive Student Task Management Application** (`projects/student-task-manager/`) — Backend-free responsive web app with task CRUD, priorities, deadlines, overdue detection, progress stats, XSS-safe DOM rendering, and `localStorage` persistence.
- **LaTeX Curriculum Vitae (`cv/cv.tex`, `cv/cv.pdf`):** Single-page, ATS-friendly CV source and compiled PDF served directly from the portfolio website.

## Technology Stack

- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES6+), SVG
- **Backend / Scripting / Data:** Python 3.12 (`sqlite3`, `unittest`, `csv`, `argparse`, `tempfile`), SQLite 3.42
- **Documentation & Diagrams:** Markdown, LaTeX, Mermaid
- **Verification & Hosting Readiness:** Python `unittest`, Playwright (headless Google Chrome), Git, GitHub Pages (`.nojekyll`, relative URLs)

## Project Directory Structure

```text
.
├── index.html
├── README.md
├── .gitignore
├── .nojekyll
├── assets/
│   ├── css/style.css
│   ├── js/main.js
│   ├── js/profile.js
│   ├── images/hero-illustration.svg
│   └── icons/favicon.svg
├── cv/
│   ├── cv.tex
│   └── README.md
├── projects/
│   ├── python-inventory-system/
│   │   ├── index.html, main.py, database.py, inventory.py, seed_data.py, test_inventory.py, README.md
│   ├── sql-library-database/
│   │   ├── index.html, schema.sql, sample_data.sql, queries.sql, views.sql, transactions.sql,
│   │   │   database_tests.py, run_demo.py, erd.mmd, README.md
│   └── student-task-manager/
│       ├── index.html, style.css, app.js, README.md
├── tests/
│   ├── website/test_portfolio_playwright.py
│   ├── website/capture_evidence.py
│   ├── test-results.md
│   └── manual-test-checklist.md
├── documentation/
│   ├── requirements.md, assessment-compliance.md, architecture.md, design-decisions.md,
│   ├── project-explanations.md, testing-report.md, limitations.md, future-improvements.md,
│   ├── github-deployment-guide.md, personalisation-checklist.md, references.md
└── evidence/
    ├── screenshots/
    ├── test-outputs/
    ├── database-outputs/
    └── screenshot-checklist.md
```

## Local Execution Instructions (Windows PowerShell)

> **macOS / Linux note:** Substitute `python3` for `python` where applicable.

### 1. Portfolio Website & Student Task Manager

```powershell
# From the repository root:
python -m http.server 8080
```

Open `http://localhost:8080/` for the main portfolio and `http://localhost:8080/projects/student-task-manager/` for the Task Manager live demo.

### 2. Python Inventory Management System

```powershell
cd projects/python-inventory-system
python main.py --demo      # Run non-interactive synthetic demonstration & CSV export
python main.py             # Launch interactive CLI menu
python -m unittest test_inventory.py -v
```

### 3. SQL Library Database Management System

```powershell
cd projects/sql-library-database
python run_demo.py         # Execute schema, views, synthetic data, Q1-Q6, and transactions
python -m unittest database_tests.py -v
```

### 4. Automated Website & Task Manager Browser Tests

Requires `playwright` (`python -m pip install playwright`) and Google Chrome:

```powershell
cd tests/website
python -m unittest test_portfolio_playwright.py -v
python capture_evidence.py
```

### 5. LaTeX CV Compilation

`cv/cv.pdf` is already compiled from `cv/cv.tex` and included in the repository. To recompile after future edits using MiKTeX / TeX Live (or Overleaf):

```powershell
cd cv
pdflatex -interaction=nonstopmode cv.tex
pdflatex -interaction=nonstopmode cv.tex
```

## Actual Verified Testing Results

- **Python Inventory (`test_inventory.py`):** 9/9 tests passed (`0.386s`) — `evidence/test-outputs/python-inventory-tests.txt`
- **SQL Library (`database_tests.py`):** 6/6 tests passed (`0.577s`) — `evidence/test-outputs/sql-library-tests.txt`
- **Playwright Browser Suite (`test_portfolio_playwright.py`):** 7/7 tests passed (`21.261s`), 0 console errors, 0 broken links, 0 horizontal overflow across `375x812`, `768x1024`, `1024x768`, and `1440x900` — `evidence/test-outputs/playwright-website-tests.txt`
- **Chrome Performance Audit:** `domContentLoadedMs = 1144 ms`, `loadEventMs = 1144 ms`, `totalResourceTransferBytes = 34,372 bytes` — `evidence/test-outputs/browser-performance-audit.json`

## Known Limitations & Personalisation Requirements

- Replace the remaining module placeholders (`[MODULE 2..4]`) listed in [documentation/personalisation-checklist.md](documentation/personalisation-checklist.md) once confirmed from your transcript.
- Capture any remaining manual terminal/DevTools/CV screenshots listed in [evidence/screenshot-checklist.md](evidence/screenshot-checklist.md).
- See [documentation/limitations.md](documentation/limitations.md) and [documentation/future-improvements.md](documentation/future-improvements.md) for architectural constraints and next steps.

## GitHub Pages Deployment

Follow [documentation/github-deployment-guide.md](documentation/github-deployment-guide.md) when ready to initialise Git, push to GitHub, and enable GitHub Pages from branch `main` (`/ (root)`).

## References

Consult [documentation/references.md](documentation/references.md) for official documentation references in Harvard format.
