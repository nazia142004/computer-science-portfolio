# Future Improvements

1. **Compile and Link Final LaTeX CV PDF:** Compile `cv/cv.tex` via MiKTeX or Overleaf to produce `cv/cv.pdf`, verify layout on one A4 page, and capture `12-latex-cv.png`.
2. **Automated GitHub Actions CI Workflow:** Add a `.github/workflows/test.yml` pipeline to run `test_inventory.py`, `database_tests.py`, and `test_portfolio_playwright.py` automatically on every push before GitHub Pages deployment.
3. **Task Manager JSON Import/Export:** Allow students to back up and restore tasks as portable `.json` files to overcome `localStorage` single-browser confinement.
4. **Inventory Barcode/CSV Bulk Import:** Extend Project 1 (`inventory.py`) to support importing batches of inventory items from CSV with row-by-row validation summaries.
5. **Interactive SQLite WebAssembly Sandbox (Optional):** Explore embedding `sql.js` (SQLite compiled to WebAssembly) on `projects/sql-library-database/index.html` so hiring managers could run read-only `SELECT` queries directly in the browser without installing Python.
6. **Full Screen-Reader & Lighthouse Audit:** Run Chrome DevTools Lighthouse and NVDA/Narrator keyboard walkthroughs after personalisation and capture `17-accessibility-performance-audit.png`.
