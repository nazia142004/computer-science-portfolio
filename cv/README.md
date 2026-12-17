# LaTeX Curriculum Vitae (`cv.tex`)

This directory contains the LaTeX source for the portfolio CV (`cv.tex`) designed for a clean, single-page, ATS-friendly layout.

## Profile Configuration Status

All primary header, profile, and education details in `cv/cv.tex` are populated for **Nazia**:

- **Location:** `Berlin, Germany`
- **Email:** `navjotnazia@gmail.com`
- **GitHub:** `nazia142004` (`https://github.com/nazia142004`)
- **LinkedIn:** `https://de.linkedin.com/in/navjot-nazia-847ab0456`
- **Career Interests:** `Data and AI`
- **Degree & Dates:** `Bachelor's of Computer Science` (`2024--2028`)

Only uncomment the **Relevant Experience** or **Languages & Certifications** blocks if you have confirmed, factual entries to add. Do **not** include your Student ID on the public CV.

## Compilation Status

- **Compiled PDF available:** `cv/cv.pdf` (single-page A4 PDF) has been compiled from `cv/cv.tex` and is served directly by the portfolio website's **Download CV PDF** control.
- **Local TeX check:** No local TeX compiler (`pdflatex`, `xelatex`, `lualatex`, `latexmk`, or `tectonic`) is installed on this Windows machine, so any future edits to `cv/cv.tex` can be recompiled via Overleaf or after installing MiKTeX / TeX Live.

## How to Compile `cv/cv.pdf`

### Option A: Windows with MiKTeX (Recommended Local Setup)

1. Install MiKTeX from <https://miktex.org/download> (accept automatic on-the-fly package installation).
2. Open Windows PowerShell in the `cv/` folder and run:

```powershell
cd cv
pdflatex -interaction=nonstopmode cv.tex
pdflatex -interaction=nonstopmode cv.tex
```

Running `pdflatex` twice resolves cross-references and hyperref metadata cleanly, producing `cv/cv.pdf`.

### Option B: TeX Live (Windows / macOS / Linux)

```powershell
cd cv
pdflatex -interaction=nonstopmode cv.tex
```

### Option C: Overleaf (Browser-Based Fallback)

1. Create a new blank project on <https://www.overleaf.com>.
2. Upload `cv/cv.tex` and compile using `pdfLaTeX`.
3. Download the compiled PDF and save it as `cv/cv.pdf` in this folder.

Once `cv/cv.pdf` exists in this directory, the portfolio website's **Download CV PDF** control will serve it automatically.
