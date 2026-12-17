"""Automated browser tests for the Portfolio Website and Student Task Manager.

Uses Playwright driving the locally installed Google Chrome browser against a
local Python HTTP server serving the repository root.
"""

from __future__ import annotations

import functools
import http.server
import socketserver
import threading
import unittest
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


REPO_ROOT = Path(__file__).resolve().parents[2]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(directory))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


class TestPortfolioAndTaskManager(unittest.TestCase):
    """End-to-end automated verification in headless Google Chrome."""

    server: socketserver.TCPServer
    base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.server, port = start_static_server(REPO_ROOT)
        cls.base_url = f"http://127.0.0.1:{port}/"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def test_01_homepage_loads_and_has_no_console_errors(self) -> None:
        context = self.browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        console_errors: list[str] = []
        page_errors: list[str] = []

        page.on(
            "console",
            lambda msg: console_errors.append(msg.text)
            if msg.type == "error"
            else None,
        )
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        response = page.goto(self.base_url, wait_until="networkidle")
        self.assertIsNotNone(response)
        self.assertEqual(response.status, 200)
        self.assertIn("Computer Science Portfolio", page.title())
        self.assertEqual(console_errors, [])
        self.assertEqual(page_errors, [])

        # Verify single H1 and required sections exist
        self.assertEqual(page.locator("h1").count(), 1)
        for sec_id in ("home", "about", "education", "skills", "projects", "cv", "contact"):
            self.assertEqual(page.locator(f"#{sec_id}").count(), 1)

        # Verify image alt text & loaded SVG
        hero_img = page.locator(".hero-visual img")
        self.assertTrue(hero_img.get_attribute("alt"))
        natural_width = hero_img.evaluate("el => el.naturalWidth")
        self.assertGreater(natural_width, 0)

        context.close()

    def test_02_internal_relative_links_resolve_without_404(self) -> None:
        pages_to_check = [
            "index.html",
            "projects/python-inventory-system/index.html",
            "projects/sql-library-database/index.html",
            "projects/student-task-manager/index.html",
        ]
        checked = 0
        for rel_page in pages_to_check:
            page_url = urljoin(self.base_url, rel_page)
            html = urllib.request.urlopen(page_url).read().decode("utf-8")
            soup = BeautifulSoup(html, "html.parser")

            for tag, attr in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")):
                for node in soup.find_all(tag):
                    target = node.get(attr)
                    if not target or target.startswith(("#", "mailto:", "http://", "https://")):
                        continue
                    resolved = urljoin(page_url, target.split("#")[0])
                    with urllib.request.urlopen(resolved) as resp:
                        self.assertEqual(resp.status, 200, f"Broken link {target} in {rel_page}")
                        checked += 1

        self.assertGreater(checked, 20)

    def test_03_theme_switching_and_persistence(self) -> None:
        context = self.browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.goto(self.base_url, wait_until="networkidle")

        self.assertEqual(page.locator("html").get_attribute("data-theme"), "light")
        page.click("#theme-toggle")
        self.assertEqual(page.locator("html").get_attribute("data-theme"), "dark")
        self.assertEqual(page.locator("#theme-toggle").get_attribute("aria-pressed"), "true")

        page.reload(wait_until="networkidle")
        self.assertEqual(page.locator("html").get_attribute("data-theme"), "dark")

        page.click("#theme-toggle")
        self.assertEqual(page.locator("html").get_attribute("data-theme"), "light")
        context.close()

    def test_04_project_filtering_and_cv_controls(self) -> None:
        context = self.browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.goto(self.base_url, wait_until="networkidle")

        self.assertEqual(page.locator(".project-card:visible").count(), 3)
        page.click("button[data-filter='python']")
        self.assertEqual(page.locator(".project-card:visible").count(), 2)
        page.click("button[data-filter='sql']")
        self.assertEqual(page.locator(".project-card:visible").count(), 2)
        page.click("button[data-filter='javascript']")
        self.assertEqual(page.locator(".project-card:visible").count(), 1)
        page.click("button[data-filter='all']")
        self.assertEqual(page.locator(".project-card:visible").count(), 3)

        # CV preview toggle and PDF download / fallback check
        self.assertFalse(page.locator("#cv-preview-panel").is_visible())
        page.click("#toggle-cv-preview")
        self.assertTrue(page.locator("#cv-preview-panel").is_visible())
        cv_pdf_path = REPO_ROOT / "cv" / "cv.pdf"
        if cv_pdf_path.exists():
            with page.expect_download() as download_info:
                page.click("#download-cv-pdf")
            download = download_info.value
            self.assertEqual(download.suggested_filename.lower(), "cv.pdf")
            self.assertTrue(page.locator("#cv-status-msg").is_hidden())
        else:
            page.click("#download-cv-pdf")
            page.wait_for_selector("#cv-status-msg:not([hidden])")
            self.assertIn("cv/cv.tex", page.locator("#cv-status-msg").inner_text())

        context.close()

    def test_05_responsive_viewports_no_horizontal_overflow_and_mobile_menu(self) -> None:
        viewports = [(375, 812), (768, 1024), (1024, 768), (1440, 900)]
        for width, height in viewports:
            context = self.browser.new_context(viewport={"width": width, "height": height})
            page = context.new_page()
            page.goto(self.base_url, wait_until="networkidle")
            overflow = page.evaluate(
                "document.documentElement.scrollWidth > window.innerWidth"
            )
            self.assertFalse(overflow, f"Horizontal overflow detected at {width}x{height}")

            if width <= 780:
                menu_btn = page.locator("#menu-toggle")
                self.assertTrue(menu_btn.is_visible())
                menu_btn.click()
                self.assertEqual(menu_btn.get_attribute("aria-expanded"), "true")
                self.assertTrue(page.locator("#primary-nav-list").is_visible())
                page.keyboard.press("Escape")
                self.assertEqual(menu_btn.get_attribute("aria-expanded"), "false")

            context.close()

    def test_06_keyboard_accessibility_skip_link_and_performance_metrics(self) -> None:
        context = self.browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.goto(self.base_url, wait_until="networkidle")

        page.keyboard.press("Tab")
        active_class = page.evaluate("document.activeElement?.className || ''")
        self.assertIn("skip-link", active_class)

        nav_timing = page.evaluate(
            """() => {
                const nav = performance.getEntriesByType('navigation')[0];
                const resources = performance.getEntriesByType('resource');
                const totalBytes = resources.reduce((sum, r) => sum + (r.transferSize || 0), 0);
                return {
                    domContentLoadedMs: Math.round(nav.domContentLoadedEventEnd),
                    loadEventMs: Math.round(nav.loadEventEnd),
                    resourceCount: resources.length,
                    totalTransferBytes: totalBytes
                };
            }"""
        )
        self.assertLess(nav_timing["loadEventMs"], 3000)
        context.close()

    def test_07_student_task_manager_full_workflow_and_persistence(self) -> None:
        context = self.browser.new_context(viewport={"width": 1280, "height": 860})
        page = context.new_page()
        console_errors: list[str] = []
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text)
            if msg.type == "error"
            else None,
        )

        task_url = urljoin(self.base_url, "projects/student-task-manager/index.html")
        page.goto(task_url, wait_until="networkidle")
        self.assertTrue(page.locator("#empty-state").is_visible())

        # Validation rejects blank title
        page.click("#submit-btn")
        self.assertTrue(page.locator("#title-error").is_visible())

        # Create future high-priority task
        page.fill("#task-title", "Prepare Portfolio Demo")
        page.fill("#task-module", "B201 Computer Science Lab")
        page.select_option("#task-priority", "high")
        page.fill("#task-deadline", "2099-01-15")
        page.fill("#task-notes", "<script>alert('xss')</script> Safe text")
        page.click("#submit-btn")

        # Create past-due task (overdue detection)
        page.fill("#task-title", "Overdue Reading Task")
        page.select_option("#task-priority", "medium")
        page.fill("#task-deadline", "2020-01-10")
        page.click("#submit-btn")

        self.assertEqual(page.locator("#stat-total").inner_text(), "2")
        self.assertEqual(page.locator("#stat-pending").inner_text(), "2")
        self.assertEqual(page.locator("#stat-overdue").inner_text(), "1")

        # Verify XSS-safe rendering (<script> did not execute, rendered as literal text)
        notes_text = page.locator(".task-notes").first.inner_text()
        self.assertIn("<script>alert('xss')</script>", notes_text)

        # Complete the overdue task and check stats
        overdue_card = page.locator(".task-card", has_text="Overdue Reading Task")
        overdue_card.locator(".task-checkbox").check()
        self.assertEqual(page.locator("#stat-completed").inner_text(), "1")
        self.assertEqual(page.locator("#stat-overdue").inner_text(), "0")
        self.assertEqual(page.locator("#completion-percent").inner_text(), "50%")

        # Edit task
        first_card = page.locator(".task-card", has_text="Prepare Portfolio Demo")
        first_card.get_by_role("button", name='Edit task "Prepare Portfolio Demo"').click()
        page.fill("#task-title", "Prepare Portfolio Final Demo")
        page.click("#submit-btn")
        self.assertEqual(
            page.locator(".task-card", has_text="Prepare Portfolio Final Demo").count(), 1
        )

        # Search and filter
        page.click("button[data-filter='completed']")
        self.assertEqual(page.locator(".task-card").count(), 1)
        page.click("button[data-filter='all']")
        page.fill("#search-input", "Final Demo")
        self.assertEqual(page.locator(".task-card").count(), 1)
        page.fill("#search-input", "")

        # Verify persistence across reload
        page.reload(wait_until="networkidle")
        self.assertEqual(page.locator("#stat-total").inner_text(), "2")
        self.assertEqual(page.locator("#completion-percent").inner_text(), "50%")

        # Delete via accessible modal confirmation
        target_card = page.locator(".task-card", has_text="Overdue Reading Task")
        target_card.get_by_role("button", name='Delete task "Overdue Reading Task"').click()
        self.assertTrue(page.locator("#confirm-dialog").is_visible())
        page.click("#confirm-proceed-btn")
        self.assertEqual(page.locator("#stat-total").inner_text(), "1")

        # Check responsive mobile layout of Task Manager
        page.set_viewport_size({"width": 375, "height": 812})
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        self.assertFalse(overflow)
        self.assertEqual(console_errors, [])
        context.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
