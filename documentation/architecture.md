# System Architecture Documentation

## 1. System Architecture Overview

The portfolio is structured as a **zero-backend static presentation hub** (`index.html`) paired with **three self-contained technical projects** and a **LaTeX CV package**. Because GitHub Pages serves static assets only, client-side JavaScript applications run directly inside the visitor's browser, while server/CLI Python and SQLite projects provide browser-readable documentation pages alongside locally executable source code and verified test logs.

### Diagram 1: Overall Portfolio System Architecture

```mermaid
flowchart TB
    User["Hiring Manager / Assessor Browser"] --> GHP["GitHub Pages Static Host (or python -m http.server)"]
    GHP --> Root["index.html + assets/css/style.css"]
    Root --> MainJS["assets/js/main.js + profile.js"]
    MainJS --> TaskApp["projects/student-task-manager/ (Client-Side Web App)"]
    TaskApp --> LS["Browser localStorage"]
    MainJS --> PyPage["projects/python-inventory-system/index.html"]
    MainJS --> SqlPage["projects/sql-library-database/index.html"]
    MainJS --> CV["cv/cv.tex + cv/cv.pdf (when compiled)"]

    Local["Local Developer Workstation (Python 3.12 + SQLite 3.42)"] --> PyCLI["projects/python-inventory-system/main.py"]
    PyCLI --> PyDB["SQLite data/inventory.db"]
    Local --> SqlDemo["projects/sql-library-database/run_demo.py"]
    SqlDemo --> SqlDB["Temporary SQLite Library DB"]
```

## 2. Website Component Relationships & Navigation Structure

`index.html` uses single-page vertical sections paired with sub-page links for live demonstrations and project guides. `assets/js/profile.js` supplies editable student metadata (`window.PORTFOLIO_PROFILE`), while `assets/js/main.js` manages theme state (`portfolio-theme`), mobile drawer toggling, active section tracking via `IntersectionObserver`, project category filtering, and CV availability checks.

### Diagram 2: Website Navigation Structure

```mermaid
flowchart LR
    Header["Sticky Header & Mobile Drawer"] --> Home["#home (Hero & Profile Links)"]
    Header --> About["#about (Academic Narrative)"]
    Header --> Edu["#education (Gisma Timeline)"]
    Header --> Skills["#skills (5 Skill Categories)"]
    Header --> Projects["#projects (Filterable Cards)"]
    Header --> CV["#cv (LaTeX Source & Preview)"]
    Header --> Contact["#contact (Email & Profiles)"]

    Projects --> P1["python-inventory-system/index.html"]
    Projects --> P2["sql-library-database/index.html"]
    Projects --> P3["student-task-manager/index.html"]
```

## 3. Directory Structure Explanation

- `index.html`, `.nojekyll`, `.gitignore`: Root entry point for GitHub Pages and Git repository hygiene.
- `assets/`: Shared design system (`css/style.css`), custom SVG illustration (`images/hero-illustration.svg`), icon (`icons/favicon.svg`), profile config (`js/profile.js`), and UI controller (`js/main.js`).
- `cv/`: LaTeX source (`cv.tex`), compilation guide (`README.md`), and target location for compiled `cv.pdf`.
- `projects/`: Three modular project folders, each containing source code, `README.md`, and static HTML entry points.
- `tests/`: Automated Playwright browser test suite (`tests/website/test_portfolio_playwright.py`), evidence capture script (`capture_evidence.py`), test summary (`test-results.md`), and manual verification checklist (`manual-test-checklist.md`).
- `documentation/`: Architecture, design justifications, compliance mapping, deployment instructions, limitations, and references.
- `evidence/`: Genuine browser screenshots (`screenshots/`), raw CLI/test logs (`test-outputs/`), and SQL query output logs (`database-outputs/`).

## 4. Technical Project Architectures

### 4.1 Python Inventory Management Workflow

```mermaid
flowchart TD
    CLI["main.py (CLI Menu / --demo)"] --> Service["inventory.py (InventoryService)"]
    Seed["seed_data.py (Synthetic Demo Items)"] --> Service
    Service --> Validate["Validation Helpers (SKU regex, non-negative qty/price)"]
    Validate -->|Valid| DB["database.py (InventoryDatabase)"]
    Validate -->|Invalid| Err["ValidationError / DuplicateProductError"]
    DB --> SQLite[("SQLite products Table")]
    Service --> CSV["export_to_csv() -> exports/*.csv"]
```

### 4.2 SQL Library Database Entity-Relationship Diagram (ERD)

*(Canonical Mermaid source is also stored in `projects/sql-library-database/erd.mmd`.)*

```mermaid
erDiagram
    CATEGORIES ||--o{ BOOKS : "categorises"
    BOOKS ||--|{ BOOK_AUTHORS : "written_via"
    AUTHORS ||--o{ BOOK_AUTHORS : "authors"
    BOOKS ||--o{ LOANS : "lent_in"
    MEMBERS ||--o{ LOANS : "borrows"

    CATEGORIES {
        int category_id PK
        string name UK
        string shelf_code UK
    }
    AUTHORS {
        int author_id PK
        string full_name
        string country
        int birth_year
    }
    BOOKS {
        int book_id PK
        string isbn UK
        string title
        int category_id FK
        int publication_year
        int total_copies
        int available_copies
    }
    BOOK_AUTHORS {
        int book_id PK,FK
        int author_id PK,FK
        int author_order
    }
    MEMBERS {
        int member_id PK
        string membership_number UK
        string full_name
        string email UK
        string membership_status
        string joined_date
    }
    LOANS {
        int loan_id PK
        int book_id FK
        int member_id FK
        string loan_date
        string due_date
        string return_date
        string status
    }
```

### 4.3 JavaScript Task Management Application Workflow

```mermaid
flowchart LR
    Load["Page Load (init)"] --> ReadLS["Read localStorage ('cs_portfolio_student_tasks_v1')"]
    ReadLS --> State["In-Memory State (tasks, filter, search, sortBy)"]
    Form["Task Form Submit / Edit"] --> Val["validateFormInput()"]
    Val -->|Pass| Mutate["Update state.tasks + saveTasksToStorage()"]
    Val -->|Fail| FieldErr["Accessible Field Error + statusBanner"]
    Controls["Search / Filter Chips / Sort Select"] --> State
    Mutate --> Render["render() via document.createElement + textContent"]
    State --> Render
    Render --> Stats["Update KPI Cards, Progress Bar & Overdue Badges"]
```

## 5. Data Storage & GitHub Pages Hosting Architecture

- **Portfolio & Task Manager:** 100% static files (`HTML`/`CSS`/`JS`/`SVG`) served via GitHub Pages CDN over HTTPS. All relative links (`assets/...`, `projects/...`, `cv/...`) avoid leading `/` slashes so the site works identically at `https://<user>.github.io/<repo>/` and locally on `http://127.0.0.1:<port>/`. `.nojekyll` disables Jekyll processing so all folders are served verbatim.
- **Task Persistence:** Stored per browser origin in `localStorage` as JSON.
- **Python & SQL Projects:** Persisted in local SQLite `.db` files (with temporary `tempfile.TemporaryDirectory()` databases used during automated testing so test runs never alter application data).
