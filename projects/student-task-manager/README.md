# Interactive Student Task Management Application

A responsive, client-side web application built with HTML5, CSS3, and Vanilla JavaScript for organising academic tasks, module deadlines, and study priorities directly in the browser without any backend server.

## Key Capabilities

- **Task CRUD:** Create, edit, toggle completion, and delete tasks with accessible modal confirmation for destructive actions.
- **Validation & Overdue Detection:** Enforces required title and valid `YYYY-MM-DD` deadlines; automatically flags uncompleted tasks past today's date as `Overdue`.
- **Search, Filter & Sort:** Real-time search across title, module, and notes; status filters (`All`, `Pending`, `Completed`, `Overdue`); sorting by deadline, priority, or creation order.
- **Live Statistics & Progress Bar:** Displays Total, Pending, Completed, and Overdue counts alongside a completion percentage indicator (`role="progressbar"`).
- **Persistence & Theme Sync:** Saves tasks locally under `localStorage` (`cs_portfolio_student_tasks_v1`) and shares light/dark theme preference (`portfolio-theme`) with the main portfolio website.
- **XSS-Safe DOM Rendering:** All user-entered fields are rendered exclusively through `document.createElement()` and `.textContent`, never `innerHTML`.

## Synthetic Sample Tasks

Clicking **Load Sample Tasks** populates four explicitly labelled synthetic sample tasks (`demo-task-1` through `demo-task-4`) with relative dates so overdue and completed states can be inspected immediately.

## Running Locally & Through GitHub Pages

1. Open `index.html` through a local HTTP server (recommended):
   ```powershell
   # From the repository root:
   python -m http.server 8080
   # Then visit http://localhost:8080/projects/student-task-manager/
   ```
2. Or launch via the **Live Demo** button in the portfolio website's Technical Projects section.

## Security & Privacy Notes

Because the application runs entirely client-side using `localStorage`, task records remain solely on the local browser/device and are not encrypted or synchronised across devices. Clearing browser site data removes persisted tasks.
