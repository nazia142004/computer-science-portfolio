/**
 * Main Portfolio Interaction Controller
 * Handles profile placeholder hydration, theme persistence, responsive mobile
 * navigation, active section highlighting, project filtering, CV preview/check,
 * and accessible contact utilities.
 */

(function () {
  "use strict";

  const THEME_KEY = "portfolio-theme";

  function isConfigured(value) {
    return typeof value === "string" && value.trim().length > 0 && !value.includes("[") && !value.includes("]");
  }

  function hydrateProfileData() {
    const profile = window.PORTFOLIO_PROFILE || {};
    const fields = {
      "student-name": profile.fullName || "Nazia",
      "student-initials": profile.initials || "N",
      "degree-programme": profile.degreeProgramme || "Bachelor’s of Computer Science",
      "university-name": profile.university || "Gisma University of Applied Sciences",
      "student-location": profile.location || "Berlin, Germany",
      "career-interests": profile.careerInterests || "Data and AI",
      "education-dates": profile.educationDates || "2024-2028",
      "contact-email-display": profile.email || "navjotnazia@gmail.com"
    };

    document.querySelectorAll("[data-profile-field]").forEach((el) => {
      const key = el.getAttribute("data-profile-field");
      if (key && fields[key]) {
        el.textContent = fields[key];
      }
    });

    // Populate academic modules safely
    const modulesList = document.getElementById("education-modules-list");
    if (modulesList && Array.isArray(profile.modules)) {
      while (modulesList.firstChild) {
        modulesList.removeChild(modulesList.firstChild);
      }
      profile.modules.forEach((mod) => {
        const li = document.createElement("li");
        li.textContent = mod;
        modulesList.appendChild(li);
      });
    }

    // Configure Email link + Copy Email button only if genuine email is configured
    const emailLink = document.getElementById("email-action-link");
    const copyEmailBtn = document.getElementById("copy-email-btn");
    const emailFeedback = document.getElementById("email-feedback");

    if (isConfigured(profile.email) && profile.email.includes("@")) {
      if (emailLink) {
        emailLink.href = `mailto:${profile.email.trim()}`;
        emailLink.removeAttribute("aria-disabled");
        emailLink.hidden = false;
      }
      if (copyEmailBtn) {
        copyEmailBtn.disabled = false;
        copyEmailBtn.addEventListener("click", async () => {
          try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
              await navigator.clipboard.writeText(profile.email.trim());
              if (emailFeedback) {
                emailFeedback.textContent = `Copied ${profile.email.trim()} to clipboard.`;
              }
            }
          } catch (_err) {
            if (emailFeedback) {
              emailFeedback.textContent = `Email address: ${profile.email.trim()}`;
            }
          }
        });
      }
    } else {
      if (emailLink) {
        emailLink.hidden = true;
      }
      if (copyEmailBtn) {
        copyEmailBtn.disabled = true;
        copyEmailBtn.title = "Configure a genuine email address in assets/js/profile.js to enable.";
      }
      if (emailFeedback) {
        emailFeedback.textContent =
          "Email link and copy button activate automatically once [EMAIL ADDRESS] is replaced in assets/js/profile.js.";
      }
    }

    // Configure GitHub & LinkedIn links across Hero, Contact, and Footer
    const githubConfigured = isConfigured(profile.githubUsername);
    const linkedinConfigured = isConfigured(profile.linkedinUrl) && /^https?:\/\//i.test(profile.linkedinUrl);

    document.querySelectorAll("[data-profile-link='github']").forEach((container) => {
      while (container.firstChild) {
        container.removeChild(container.firstChild);
      }
      if (githubConfigured) {
        const link = document.createElement("a");
        link.className = "profile-pill";
        link.href = `https://github.com/${encodeURIComponent(profile.githubUsername.trim())}`;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = `GitHub: ${profile.githubUsername.trim()}`;
        container.appendChild(link);
      } else {
        const span = document.createElement("span");
        span.className = "profile-pill is-unconfigured";
        span.textContent = "GitHub: [GITHUB USERNAME] (configure before deploy)";
        container.appendChild(span);
      }
    });

    document.querySelectorAll("[data-profile-link='linkedin']").forEach((container) => {
      while (container.firstChild) {
        container.removeChild(container.firstChild);
      }
      if (linkedinConfigured) {
        const link = document.createElement("a");
        link.className = "profile-pill";
        link.href = profile.linkedinUrl.trim();
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "LinkedIn Profile";
        container.appendChild(link);
      } else {
        const span = document.createElement("span");
        span.className = "profile-pill is-unconfigured";
        span.textContent = "LinkedIn: [LINKEDIN URL] (configure before deploy)";
        container.appendChild(span);
      }
    });
  }

  function initThemeToggle() {
    const themeToggleBtn = document.getElementById("theme-toggle");
    const themeLabel = document.getElementById("theme-label");

    function applyTheme(theme) {
      const resolved = theme === "dark" ? "dark" : "light";
      document.documentElement.setAttribute("data-theme", resolved);
      if (themeToggleBtn) {
        themeToggleBtn.setAttribute("aria-pressed", String(resolved === "dark"));
      }
      if (themeLabel) {
        themeLabel.textContent = resolved === "dark" ? "Light Mode" : "Dark Mode";
      }
      try {
        localStorage.setItem(THEME_KEY, resolved);
      } catch (_err) {
        // Ignore storage restrictions.
      }
    }

    let initialTheme = "light";
    try {
      const saved = localStorage.getItem(THEME_KEY);
      if (saved === "dark" || saved === "light") {
        initialTheme = saved;
      } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
        initialTheme = "dark";
      }
    } catch (_err) {
      initialTheme = "light";
    }

    applyTheme(initialTheme);

    if (themeToggleBtn) {
      themeToggleBtn.addEventListener("click", () => {
        const current = document.documentElement.getAttribute("data-theme");
        applyTheme(current === "dark" ? "light" : "dark");
      });
    }
  }

  function initMobileNavigation() {
    const menuToggle = document.getElementById("menu-toggle");
    const navMenu = document.getElementById("primary-nav-list");
    if (!menuToggle || !navMenu) {
      return;
    }

    function setMenuOpen(open) {
      navMenu.classList.toggle("is-open", open);
      menuToggle.setAttribute("aria-expanded", String(open));
      menuToggle.textContent = open ? "Close" : "Menu";
    }

    menuToggle.addEventListener("click", () => {
      const isOpen = menuToggle.getAttribute("aria-expanded") === "true";
      setMenuOpen(!isOpen);
    });

    navMenu.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => setMenuOpen(false));
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && navMenu.classList.contains("is-open")) {
        setMenuOpen(false);
        menuToggle.focus();
      }
    });
  }

  function initActiveSectionHighlighting() {
    const navLinks = Array.from(document.querySelectorAll(".nav-link"));
    const sections = navLinks
      .map((link) => {
        const targetId = link.getAttribute("href");
        return targetId && targetId.startsWith("#") ? document.querySelector(targetId) : null;
      })
      .filter(Boolean);

    if (sections.length === 0) {
      return;
    }

    function setActiveLink(id) {
      navLinks.forEach((link) => {
        const match = link.getAttribute("href") === `#${id}`;
        link.classList.toggle("active", match);
        if (match) {
          link.setAttribute("aria-current", "location");
        } else {
          link.removeAttribute("aria-current");
        }
      });
    }

    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              setActiveLink(entry.target.id);
            }
          });
        },
        { rootMargin: "-30% 0px -55% 0px", threshold: 0.05 }
      );
      sections.forEach((sec) => observer.observe(sec));
    }
  }

  function initProjectFiltering() {
    const filterButtons = Array.from(document.querySelectorAll(".filter-btn"));
    const projectCards = Array.from(document.querySelectorAll(".project-card"));
    const filterCount = document.getElementById("project-filter-count");

    if (filterButtons.length === 0 || projectCards.length === 0) {
      return;
    }

    function applyFilter(category) {
      let visibleCount = 0;
      projectCards.forEach((card) => {
        const tags = (card.getAttribute("data-categories") || "").split(/\s+/);
        const matches = category === "all" || tags.includes(category);
        card.hidden = !matches;
        if (matches) {
          visibleCount += 1;
        }
      });

      filterButtons.forEach((btn) => {
        const isActive = btn.getAttribute("data-filter") === category;
        btn.classList.toggle("active", isActive);
        btn.setAttribute("aria-pressed", String(isActive));
      });

      if (filterCount) {
        filterCount.textContent = `Showing ${visibleCount} of ${projectCards.length} projects`;
      }
    }

    filterButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        applyFilter(btn.getAttribute("data-filter") || "all");
      });
    });

    applyFilter("all");
  }

  function initCvControls() {
    const togglePreviewBtn = document.getElementById("toggle-cv-preview");
    const previewPanel = document.getElementById("cv-preview-panel");
    const downloadPdfBtn = document.getElementById("download-cv-pdf");
    const cvStatusMsg = document.getElementById("cv-status-msg");

    if (togglePreviewBtn && previewPanel) {
      togglePreviewBtn.addEventListener("click", () => {
        const willOpen = previewPanel.hidden;
        previewPanel.hidden = !willOpen;
        togglePreviewBtn.setAttribute("aria-expanded", String(willOpen));
        togglePreviewBtn.textContent = willOpen ? "Hide Structured CV" : "View Structured CV";
      });
    }

    if (downloadPdfBtn) {
      downloadPdfBtn.addEventListener("click", async () => {
        const pdfPath = downloadPdfBtn.getAttribute("data-cv-path") || "cv/cv.pdf";
        if (window.location.protocol === "file:") {
          if (cvStatusMsg) {
            cvStatusMsg.hidden = false;
            cvStatusMsg.textContent =
              "Open the site over HTTP (e.g. python -m http.server) or compile cv/cv.tex using pdflatex per cv/README.md to download cv/cv.pdf.";
          }
          return;
        }

        try {
          const response = await fetch(pdfPath, { method: "HEAD" });
          if (response.ok) {
            const tempLink = document.createElement("a");
            tempLink.href = pdfPath;
            tempLink.download = "cv.pdf";
            document.body.appendChild(tempLink);
            tempLink.click();
            document.body.removeChild(tempLink);
            if (cvStatusMsg) {
              cvStatusMsg.hidden = true;
            }
          } else if (cvStatusMsg) {
            cvStatusMsg.hidden = false;
            cvStatusMsg.textContent =
              "cv/cv.pdf has not been compiled yet in this workspace (no local LaTeX compiler installed). Compile cv/cv.tex using MiKTeX, TeX Live, or Overleaf as documented in cv/README.md.";
          }
        } catch (_err) {
          if (cvStatusMsg) {
            cvStatusMsg.hidden = false;
            cvStatusMsg.textContent =
              "Unable to verify cv/cv.pdf automatically. Compile cv/cv.tex using the instructions in cv/README.md.";
          }
        }
      });
    }
  }

  function initBackToTop() {
    const backToTopBtn = document.getElementById("back-to-top-btn");
    if (!backToTopBtn) {
      return;
    }
    backToTopBtn.addEventListener("click", () => {
      const reducedMotion =
        window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({
        top: 0,
        behavior: reducedMotion ? "auto" : "smooth"
      });
    });
  }

  function init() {
    hydrateProfileData();
    initThemeToggle();
    initMobileNavigation();
    initActiveSectionHighlighting();
    initProjectFiltering();
    initCvControls();
    initBackToTop();
  }

  init();
})();
