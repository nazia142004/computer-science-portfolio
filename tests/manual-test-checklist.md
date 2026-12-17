# Manual Verification Checklist

Use this checklist after replacing personal placeholders (`documentation/personalisation-checklist.md`) and compiling `cv/cv.pdf`.

| Check ID | Area | Procedure | Status |
| --- | --- | --- | --- |
| MAN-01 | Personalisation | Open `index.html` and confirm zero `[...]` placeholder strings remain visible. | Pending student input |
| MAN-02 | Privacy | Verify Student ID is **not** present in `index.html`, `assets/js/profile.js`, or `cv/cv.tex`. | Verified locally (pending final check) |
| MAN-03 | LaTeX CV | Compile `cv/cv.tex` with `pdflatex` (MiKTeX/TeX Live/Overleaf) and inspect `cv/cv.pdf` for single-page fit and clickable hyperlinks. | Pending TeX compilation |
| MAN-04 | Email & Socials | Click configured `Send Email`, `Copy Email Address`, `GitHub`, and `LinkedIn` links in Chrome to verify real destination URLs. | Pending student config |
| MAN-05 | Keyboard & Screen Reader | Tab through every control on `index.html` and `projects/student-task-manager/index.html`; verify focus ring visibility and screen reader announcements (Windows Narrator or NVDA). | Pending manual screen reader check |
| MAN-06 | Lighthouse Audit | Open Chrome DevTools -> Lighthouse (Desktop & Mobile) on local HTTP server and record Performance, Accessibility, Best Practices, and SEO scores. | Pending manual DevTools capture |
| MAN-07 | Python Interactive CLI | Run `python projects/python-inventory-system/main.py`, exercise menu options `1`–`11` manually, and quit with `0`. | Pending manual CLI walkthrough |
| MAN-08 | GitHub Pages Live Check | After pushing to GitHub and enabling Pages, verify the live `github.io` URL on desktop and mobile. | Pending deployment |
