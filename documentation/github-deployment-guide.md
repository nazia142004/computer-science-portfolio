# GitHub Repository & GitHub Pages Deployment Guide

Follow these steps (using **Windows PowerShell**) after completing the `personalisation-checklist.md` and compiling `cv/cv.pdf`.

> **Important Assessment Rule:** Once you submit your Git repository URL to Canvas, do **not** push any further commits after the deadline.

## Step 1: Verify `.gitignore` and Remove Private/Unwanted Files

Ensure `B201 Reassessment Brief (1).pdf` and any local `.db` files are ignored by `.gitignore` and will not be pushed:

```powershell
git status
```

## Step 2: Initialise Local Git Repository and Create Clean Commits

From the repository root folder:

```powershell
git init -b main
git add .
git status
git commit -m "Implement computer science portfolio website, CV source, projects, tests, and documentation"
```

*(Never fabricate or backdate commit timestamps.)*

## Step 3: Create the Remote GitHub Repository

1. Sign in to GitHub (<https://github.com>).
2. Click **New repository** and name it (for example, `computer-science-portfolio`).
3. Keep the repository **Public** (required for free GitHub Pages on standard accounts) and do **not** initialise it with a second `README` or `.gitignore`.

## Step 4: Connect Remote and Push Files

```powershell
git remote add origin https://github.com/nazia142004/computer-science-portfolio.git
git push -u origin main
```

## Step 5: Enable GitHub Pages

1. Open your repository on GitHub and go to **Settings** &rarr; **Pages**.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Select branch **`main`** and folder **`/ (root)`**, then click **Save**.
4. Wait 1&ndash;3 minutes for the **Actions / Pages build and deployment** workflow to complete.
5. Note your live URL:
   `https://nazia142004.github.io/computer-science-portfolio/`

## Step 6: Verify Deployed Website

Open the live GitHub Pages URL in Chrome and verify:

1. Root page, styles, and `assets/images/hero-illustration.svg` load cleanly without 404 errors (thanks to relative URLs and `.nojekyll`).
2. Light/Dark mode toggle persists across reload.
3. Project cards filter properly and `projects/student-task-manager/` runs live.
4. Configured email, GitHub, and LinkedIn links work, and `cv/cv.pdf` downloads properly.
5. Save screenshots of your GitHub repository, Pages settings, and live URL for your academic report appendix.
