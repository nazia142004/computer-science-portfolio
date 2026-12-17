# Assessment Compliance Matrix

Maps every university requirement from the B201 Individual Project assessment brief and development specification against implemented artefacts, verification methods, and remaining student actions.

## 1. Mandatory University & Brief Requirements

| Requirement | Implemented Component | File Location | Evidence / Verification | Status | Outstanding Action |
| --- | --- | --- | --- | --- | --- |
| Personal CS portfolio website (GitHub Pages compatible) | Static responsive portfolio with relative paths & `.nojekyll` | `index.html`, `assets/`, `.nojekyll` | Playwright tests `WEB-01`..`WEB-06` passed; 7 screenshots captured | Completed locally | Replace placeholders & deploy to GitHub Pages |
| Well-structured & documented GitHub-ready repository | Organised directory tree, `.gitignore`, root & per-project `README.md` | `README.md`, `.gitignore`, `projects/*/README.md` | Directory inspection & link checks passed | Completed locally | Initialise Git, commit, and push to GitHub |
| Professional CV created using LaTeX | Single-page ATS-friendly LaTeX CV source, compiled PDF & guide | `cv/cv.tex`, `cv/cv.pdf`, `cv/README.md` | Single-page `cv/cv.pdf` verified & served on portfolio | Completed | Capture `12-latex-cv.png` screenshot if required for report |
| Relevant technical exercises demonstrating CS skills | 3 projects (Python CLI, SQLite 3NF DB, JS Task Manager) | `projects/*` | Python `9/9`, SQL `6/6`, Playwright `7/7` passed | Completed & verified | None (optional manual CLI walkthrough) |
| Clear, maintainable source code | Modular layered Python, normalised SQL, safe Vanilla JS | `assets/js/`, `projects/*` | Code review & automated unit/browser tests | Completed | Student personal code review prior to viva/report |
| Justified technical & design decisions | Architecture, design rationale, trade-offs & alternatives | `documentation/design-decisions.md`, `documentation/architecture.md` | Documented with 5 Mermaid diagrams | Completed | Reference in final academic report |
| Evidence of functionality & technical evaluation | Genuine screenshots, raw test/DB logs, performance metrics | `evidence/screenshots/`, `evidence/test-outputs/`, `evidence/database-outputs/` | Real test logs & browser metrics saved | Partially completed | Capture manual CLI/DevTools/CV screenshots per `evidence/screenshot-checklist.md` |
| Editable personal info without exposing private ID | Centralised `profile.js` + public/private separation | `assets/js/profile.js`, `documentation/personalisation-checklist.md` | Confirmed Student ID absent from web/CV files | Completed | Student fills verified personal details |
| Preparation for <3,000-word LaTeX project report | Structured docs & factual evidence mapped to all 9 report sections | `documentation/*`, `tests/test-results.md` | All factual inputs ready (report not written yet) | Completed (prep) | Student authors final LaTeX report after GitHub deploy |

## 2. Additional Quality & Engineering Enhancements Selected

| Enhancement | Purpose | File Location | Status |
| --- | --- | --- | --- |
| Browser-readable HTML guide pages for Python & SQL projects | Allows hiring managers on GitHub Pages to inspect architecture, run commands, and test evidence directly in-browser | `projects/python-inventory-system/index.html`, `projects/sql-library-database/index.html` | Completed & link-tested |
| Automated Playwright end-to-end test suite | Verifies zero console errors, zero broken links, theme persistence, XSS safety, and 4 responsive viewports | `tests/website/test_portfolio_playwright.py` | Completed (`7/7` passed) |
| Smart profile & CV link gating | Prevents broken `mailto:` or `404` PDF links while placeholders/TeX PDF remain unconfigured | `assets/js/main.js` | Completed & verified |
