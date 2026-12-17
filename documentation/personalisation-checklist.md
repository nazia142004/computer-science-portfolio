# Personalisation Checklist (Required Before Submission)

Replace every placeholder below with your verified personal information. **Do not publish private identifiers such as your Student ID on the public website or public CV.**

## 1. Profile Fields & Remaining Placeholders

| Field / Placeholder | Where It Appears | Publicly Visible? | Current Status |
| --- | --- | --- | --- |
| Student Name (`Nazia`) | `assets/js/profile.js`, `index.html`, `cv/cv.tex` | Yes | **Configured** (`Nazia`, initials `N`) |
| `[STUDENT ID]` | Academic report cover sheet only (intentionally excluded from `index.html` & `cv.tex`) | **No (keep private)** | Record only in your separate Canvas LaTeX report |
| Degree Programme | `assets/js/profile.js`, `index.html`, `cv/cv.tex` | Yes | **Configured** (`Bachelor’s of Computer Science`) |
| Location | `assets/js/profile.js`, `index.html`, `cv/cv.tex` | Yes | **Configured** (`Berlin, Germany`) |
| Email Address | `assets/js/profile.js`, `index.html`, `cv/cv.tex` | Yes | **Configured** (`navjotnazia@gmail.com` — activates `mailto:` & Copy button) |
| GitHub Username | `assets/js/profile.js`, `cv/cv.tex`, `documentation/github-deployment-guide.md` | Yes | **Configured** (`nazia142004`) |
| LinkedIn URL | `assets/js/profile.js`, `cv/cv.tex` | Yes | **Configured** (`https://de.linkedin.com/in/navjot-nazia-847ab0456`) |
| Career Interests | `assets/js/profile.js`, `index.html`, `cv/cv.tex` | Yes | **Configured** (`Data and AI`) |
| Education Dates | `assets/js/profile.js`, `index.html`, `cv/cv.tex` | Yes | **Configured** (`2024-2028`) |
| `[MODULE 2..4]` | `assets/js/profile.js`, `index.html` | Yes | **Pending** — replace with confirmed module names from your official timetable/transcript |

## 2. Optional Sections to Confirm or Omit

- **Confirmed Work Experience / Languages / Certifications (`cv/cv.tex`):** Currently commented out so nothing is fabricated. Uncomment and complete **only** with verified factual items.
- **About Me Narrative (`index.html`):** Review both cards in `#about` so the phrasing accurately reflects your personal voice and career goals.

## 3. Pre-Deployment Verification Steps

1. Update `assets/js/profile.js` and fallback text in `index.html` and `README.md`.
2. Update `cv/cv.tex` and compile `cv/cv.pdf` using `pdflatex` (or Overleaf).
3. Re-run `tests/website/test_portfolio_playwright.py` and verify zero errors.
4. Capture any remaining manual terminal/CV/DevTools screenshots listed in `evidence/screenshot-checklist.md`.
