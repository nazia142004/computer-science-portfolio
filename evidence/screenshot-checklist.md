# Evidence & Screenshot Inventory

## 1. Automated Browser Screenshots Already Captured (`evidence/screenshots/`)

The following screenshots were genuinely captured from the live local HTTP server in headless Google Chrome via `tests/website/capture_evidence.py`:

- `01-homepage-desktop.png` (1440x900 desktop hero & navigation)
- `02-about-and-education.png` (About Me & Education timeline)
- `03-technical-skills.png` (Five structured Technical Skills categories)
- `04-projects-section.png` (Filterable Technical Projects cards)
- `10-student-task-manager.png` (Student Task Manager initial empty state)
- `11-task-manager-functionality.png` (Student Task Manager populated with synthetic demo tasks & KPI progress)
- `13-mobile-responsive-website.png` (375x812 mobile layout)
- `14-tablet-responsive-website.png` (768x1024 tablet layout)
- `15-dark-mode.png` (1440x900 dark mode state)

## 2. Terminal, Database & Audit Logs Already Captured

- `evidence/test-outputs/python-inventory-tests.txt` (`python -m unittest test_inventory.py -v`)
- `evidence/test-outputs/python-inventory-demo.txt` (`python main.py --demo`)
- `evidence/test-outputs/sql-library-tests.txt` (`python -m unittest database_tests.py -v`)
- `evidence/database-outputs/sql-library-demo.txt` (`python run_demo.py`)
- `evidence/test-outputs/playwright-website-tests.txt` (`python -m unittest test_portfolio_playwright.py -v`)
- `evidence/test-outputs/browser-performance-audit.json` (Chrome `PerformanceNavigationTiming` & DOM audit)

## 3. Screenshots Requiring Manual Capture on Student Workstation

To avoid fabricating simulated terminal or uncompiled PDF screenshots, capture these remaining screenshots directly on your screen before writing the academic report:

| Filename | What to Capture | Command / Interface to Open |
| --- | --- | --- |
| `05-python-inventory-execution.png` | PowerShell terminal running the Python inventory CLI | `cd projects/python-inventory-system; python main.py --demo` |
| `06-python-unit-test-results.png` | PowerShell terminal showing `test_inventory.py` passing | `cd projects/python-inventory-system; python -m unittest test_inventory.py -v` |
| `07-sql-database-schema.png` | `schema.sql` / rendered Mermaid ERD (`erd.mmd`) | Open `projects/sql-library-database/schema.sql` or preview `erd.mmd` in VS Code / Mermaid Live |
| `08-sql-query-results.png` | PowerShell terminal showing Q1–Q6 outputs | `cd projects/sql-library-database; python run_demo.py` |
| `09-sql-database-testing.png` | PowerShell terminal showing `database_tests.py` passing | `cd projects/sql-library-database; python -m unittest database_tests.py -v` |
| `12-latex-cv.png` | Compiled `cv/cv.pdf` opened in PDF viewer | Compile `cv/cv.tex` with MiKTeX/Overleaf, open `cv/cv.pdf` |
| `16-website-test-results.png` | PowerShell terminal showing Playwright suite passing | `cd tests/website; python -m unittest test_portfolio_playwright.py -v` |
| `17-accessibility-performance-audit.png` | Chrome DevTools Lighthouse audit panel | Serve repo (`python -m http.server 8080`), open Chrome DevTools -> Lighthouse -> Analyze page load |
| `18-project-directory-structure.png` | VS Code Explorer or PowerShell tree of the repository | `Get-ChildItem -Recurse -Depth 2` or VS Code Explorer sidebar |
