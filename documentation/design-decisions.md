# Design Decisions and Academic Justification

This document records the engineering rationale, advantages, trade-offs, and rejected alternatives for each major architectural, design, and tooling decision in the portfolio.

## 1. Static Website Architecture & GitHub Pages Compatibility

- **Decision:** Build the portfolio as a purely static site anchored by root `index.html`, relative URLs, and `.nojekyll`.
- **Rationale:** GitHub Pages hosts static HTML/CSS/JS directly from a repository branch with zero server administration cost and HTTPS enabled by default.
- **Benefits:** High reliability, low latency, zero hosting fees, version-controlled deployment, and predictable offline/local testing via `python -m http.server`.
- **Disadvantages:** Cannot run Python or SQLite directly on the web server, and cannot send contact-form emails server-side.
- **Alternatives Considered:** Flask/Django dynamic hosting (e.g., Render/Heroku), rejected because it introduces external hosting dependencies, cold-start failures, and unnecessary complexity prohibited by the brief.

## 2. Vanilla HTML5, CSS3, and JavaScript (Avoiding Frameworks)

- **Decision:** Implement both the portfolio and the Student Task Manager using semantic HTML5, modern CSS (Grid, Flexbox, custom properties), and Vanilla ES6 JavaScript without React, Bootstrap, or jQuery.
- **Rationale:** Keeps the codebase concise, dependency-free, and straightforward to inspect, explain, and maintain in an individual academic assessment.
- **Benefits:** Small transfer payload (measured via Playwright performance audit), zero `node_modules` supply-chain risk, no build step required before pushing to GitHub Pages, and direct demonstration of core web standards.
- **Disadvantages:** Manual DOM rendering (`document.createElement`) requires slightly more boilerplate than declarative framework templates.
- **Alternatives Considered:** React + Vite or Tailwind CSS; rejected because build tooling adds opaque generated bundles without improving functionality for a three-project portfolio.

## 3. Python 3 for Application Development

- **Decision:** Implement Project 1 (Inventory Management System) and the verification runners for Project 2 and browser testing in Python 3.12 using standard-library modules (`sqlite3`, `unittest`, `csv`, `argparse`, `tempfile`).
- **Rationale:** Python's readability, explicit exception hierarchy, and built-in database/testing modules make modular layered design clear and self-contained.
- **Benefits:** Zero third-party package requirements to run the inventory app or database tests; clean separation across `database.py`, `inventory.py`, `seed_data.py`, and `main.py`.
- **Disadvantages:** CLI execution happens in a local terminal rather than inside the browser; mitigated by providing a dedicated browser-readable guide page (`projects/python-inventory-system/index.html`) and saved execution logs.
- **Alternatives Considered:** Node.js CLI or Java console app; rejected because Python 3 + `sqlite3` is natively installed and aligns directly with the module stack.

## 4. SQLite for Relational Database Projects

- **Decision:** Use SQLite 3 (`sqlite3`) for both Project 1 persistence and Project 2 (Library Database Management System).
- **Rationale:** SQLite provides full ACID transactions, `CHECK` constraints, `UNIQUE` indexes, CTEs, views, and foreign-key enforcement inside a single-file serverless engine.
- **Benefits:** Portable across Windows/macOS/Linux with zero daemon installation, making automated test reproduction in temporary directories deterministic.
- **Disadvantages:** SQLite disables foreign-key enforcement by default per connection; mitigated by executing `PRAGMA foreign_keys = ON;` on every connection and verifying enforcement in `database_tests.py`.
- **Alternatives Considered:** PostgreSQL or MySQL; rejected because requiring assessors to install and configure a separate database daemon impairs local reproducibility.

## 5. LaTeX for CV Preparation

- **Decision:** Author `cv/cv.tex` using standard `article` class packages (`geometry`, `hyperref`, `enumitem`, `titlesec`, `xcolor`) for a single-page ATS-friendly CV.
- **Rationale:** Satisfies the university requirement for a LaTeX-created CV with deterministic typography and clean version control in Git.
- **Benefits:** Text-based diffs, clear separation of content and styling, and crisp vector PDF output once compiled.
- **Disadvantages:** Requires a local TeX distribution (`MiKTeX` or `TeX Live`) or Overleaf to compile `cv.pdf`; because no TeX compiler is installed on the current test workstation, `cv/cv.pdf` generation is documented transparently as an outstanding pre-submission step.
- **Alternatives Considered:** Exporting a Word/HTML CV to PDF; explicitly rejected to maintain strict academic honesty.

## 6. Separation of Portfolio Website and Technical Projects

- **Decision:** Isolate each project under `projects/<project-name>/` with its own `README.md`, tests, and static web page, linked cleanly from `index.html`.
- **Rationale:** Keeps responsibilities cohesive so each project can be cloned, tested, and graded independently without coupling to the portfolio's styles or scripts.
- **Benefits:** Clear directory structure, independent testability, and reusable modular components.
- **Disadvantages:** Minor navigation shell duplication across project HTML guide pages; acceptable given the small page count (3 sub-pages).

## 7. Visual Design: Navy/White/Blue Palette, Typography & Responsive Layout

- **Decision:** Use a restrained navy (`#0b1d3a`), slate, white, and blue (`#1d63dc`) palette driven by CSS custom properties (`:root` and `[data-theme="dark"]`), system UI font stacks, and CSS Grid/Flexbox breakpoints (`960px`, `780px`, `520px`).
- **Rationale:** Presents a calm, hiring-manager-ready engineering aesthetic with reliable text contrast in both light and dark modes, zero external web-font latency or CDN tracking, and zero horizontal overflow from `375px` mobile to `1440px` desktop.
- **Alternatives Considered:** Google Fonts CDN or heavy animation libraries; rejected to eliminate third-party network dependencies and keep motion minimal (`prefers-reduced-motion` compliant).

## 8. Accessibility, Navigation & Ethical Contact Design

- **Decision:** Implement semantic landmarks, a keyboard skip link, `aria-pressed` state on filters and theme toggles, `aria-expanded` + Escape handling on the mobile menu, and an email copy/link mechanism that only activates once a real email is configured (with no fake contact form).
- **Rationale:** Aligns with WCAG 2.2 Level AA principles and avoids deceptive UI controls that fail silently on static hosting.

## 9. Database Normalisation (3NF), Validation & Error Handling

- **Decision:** Normalise the library database to Third Normal Form (`authors`, `categories`, `books`, `book_authors`, `members`, `loans`) and enforce rules at both the application layer (`inventory.py`) and database layer (`CHECK`, `UNIQUE`, `NOT NULL`, `FOREIGN KEY`).
- **Rationale:** Eliminates transitive dependencies and update anomalies (e.g., co-authored books via `book_authors`) while guaranteeing data integrity even if records are modified outside Python.
- **Alternatives Considered:** Storing comma-separated author strings inside `books`; rejected because it violates 1NF and prevents reliable per-author querying.

## 10. Safe DOM Manipulation & Security Controls

- **Decision:** Construct all dynamic task cards and profile links in JavaScript using `document.createElement()` and `.textContent`, and execute all SQL statements using `?` parameter binding.
- **Rationale:** Prevents Cross-Site Scripting (XSS) from untrusted task titles/notes and prevents SQL injection in Python/SQLite operations.

## 11. Automated Testing Approach

- **Decision:** Combine Python `unittest` suites (for Project 1 business logic and Project 2 database constraints) with headless Chrome Playwright tests (`tests/website/test_portfolio_playwright.py`) across both the portfolio and Task Manager.
- **Rationale:** Automated tests catch platform-specific bugs (such as Windows file locking on unclosed SQLite connections, discovered and fixed in `database.py`) and verify interactive DOM state, persistence, and responsive layouts reproducibly.
