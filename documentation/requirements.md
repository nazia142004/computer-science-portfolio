# Portfolio Requirements Specification

## 1. Assessment Context

- **Institution:** Gisma University of Applied Sciences (School of Computer Science)
- **Module:** B201 Computer Science Lab (Individual Project)
- **Target Persona:** Computer Science student applying for a working student position, evaluated by a technical hiring manager and module assessors.
- **Submission Constraint:** Final academic report (under 3,000 words, compiled to PDF via LaTeX) linking to the GitHub repository and live GitHub Pages portfolio URL. This workspace covers the **complete local practical implementation** prior to GitHub publication and final report authoring.

## 2. Functional Requirements

| ID | Requirement | Target Component | Priority |
| --- | --- | --- | --- |
| FR-01 | Static portfolio website compatible with GitHub Pages root or subdirectory hosting | `index.html`, `assets/` | Mandatory |
| FR-02 | Responsive navigation bar (`Home`, `About`, `Education`, `Skills`, `Projects`, `CV`, `Contact`) with mobile drawer and active section highlighting | `index.html`, `assets/js/main.js` | Mandatory |
| FR-03 | Light and dark theme switching with `localStorage` persistence | `assets/css/style.css`, `assets/js/main.js` | Mandatory |
| FR-04 | Interactive filtering of technical project cards by technology/category | `index.html`, `assets/js/main.js` | Mandatory |
| FR-05 | Editable personal information placeholders without exposing Student ID publicly | `assets/js/profile.js`, `cv/cv.tex` | Mandatory |
| FR-06 | Single-page ATS-friendly LaTeX CV source and compilation instructions | `cv/cv.tex`, `cv/README.md` | Mandatory |
| FR-07 | Modular Python + SQLite CLI inventory manager with CRUD, validation, search/filter, low-stock alerts, valuation, CSV export, and `unittest` coverage | `projects/python-inventory-system/` | Mandatory |
| FR-08 | Normalised SQLite library database (6 tables, constraints, views, queries, transactions, ERD, integrity tests) | `projects/sql-library-database/` | Mandatory |
| FR-09 | Responsive client-side Student Task Manager web app with CRUD, priorities, deadlines, overdue detection, statistics, and `localStorage` | `projects/student-task-manager/` | Mandatory |
| FR-10 | Honest CV and contact behaviour with no broken links or misleading non-functional forms | `index.html`, `assets/js/main.js` | Mandatory |

## 3. Non-Functional Requirements

- **Accessibility (WCAG 2.2 Level AA principles):** Semantic landmarks, single `<h1>`, skip-to-content link, keyboard navigation, visible focus outlines, `prefers-reduced-motion`, ARIA attributes, and accessible form labels.
- **Security & Privacy:** Zero secrets or tracking scripts; XSS-safe DOM creation (`textContent` rather than `innerHTML`); parameterised SQL queries; Python input validation; strict separation of private Student ID from public files.
- **Maintainability:** Modular files, PEP 8 Python style, CSS custom properties, and clear per-project `README.md` guides.
- **Portability:** Pure static frontend (HTML5/CSS3/Vanilla JS) with relative paths; Python/SQLite modules require only the Python 3 standard library.
