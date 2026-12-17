# Known Limitations

This document records factual technical, environmental, and scope limitations observed during development and verification.

1. **Static Hosting Constraint (No Backend Execution):**
   GitHub Pages serves static files only. Visitors cannot execute `projects/python-inventory-system/main.py` or `projects/sql-library-database/run_demo.py` inside the web browser; they must clone/download the repository and run Python 3 locally.
2. **Client-Side Storage Scope (`localStorage`):**
   The Student Task Manager stores tasks in the visitor's local browser storage (`localStorage`). Data does not synchronise across devices or browsers, is unencrypted at rest on the local machine, and is erased if browser site data is cleared.
3. **No Local TeX Compiler on Test Workstation:**
   No local TeX compiler (`pdflatex`, `xelatex`, `lualatex`, `latexmk`, or `tectonic`) was installed on the test workstation. `cv/cv.pdf` was compiled externally (e.g., via Overleaf) and saved into `cv/cv.pdf`; `12-latex-cv.png` remains on the manual screenshot checklist.
4. **Synthetic Demonstration Datasets:**
   All sample inventory items (`seed_data.py`), library catalogue/loan records (`sample_data.sql`), and sample tasks are synthetic datasets created strictly for software verification. They do not represent empirical measurements or real institutional records.
5. **Unconfirmed Module Placeholders (`[MODULE 2..4]`):**
   Primary personal profile details (`Nazia`, degree programme, Berlin/Germany, email, GitHub, LinkedIn, Data and AI interests, and `2024-2028` dates) are configured, while `[MODULE 2..4]` in the Education section remain placeholders until confirmed from the official transcript prior to GitHub deployment.
6. **Accessibility & Audit Scope:**
   Automated Playwright checks verified zero console errors, zero HTTP 404 links, single `<h1>`, `alt` attributes, keyboard skip-link focus, and zero horizontal overflow across four viewports, while Lighthouse CLI was not installed on this workstation. Automated checks cannot guarantee full WCAG 2.2 AA compliance without manual screen-reader and colour-contrast inspection.
7. **Unpublished GitHub Repository:**
   Git commits, remote pushing, and GitHub Pages activation have not been executed yet and remain intentionally separate pre-submission tasks for the student.
