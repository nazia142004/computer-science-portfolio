"""Capture genuine browser screenshots and performance metrics via Playwright.

Saves browser-rendered PNG screenshots into evidence/screenshots/ and prints
live browser performance/DOM audit measurements.
"""

from __future__ import annotations

import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright


REPO_ROOT = Path(__file__).resolve().parents[2]
SCREENSHOT_DIR = REPO_ROOT / "evidence" / "screenshots"
TEST_OUTPUT_DIR = REPO_ROOT / "evidence" / "test-outputs"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def start_server() -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, port


def capture_all() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    TEST_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    server, port = start_server()
    base_url = f"http://127.0.0.1:{port}/"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)

            # 1. Desktop Homepage, About/Education, Skills, Projects, Dark Mode
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            console_errors: list[str] = []
            page.on(
                "console",
                lambda m: console_errors.append(m.text) if m.type == "error" else None,
            )

            page.goto(base_url, wait_until="networkidle")
            page.screenshot(path=str(SCREENSHOT_DIR / "01-homepage-desktop.png"))

            page.locator("#about").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(SCREENSHOT_DIR / "02-about-and-education.png"))

            page.locator("#skills").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(SCREENSHOT_DIR / "03-technical-skills.png"))

            page.locator("#projects").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(SCREENSHOT_DIR / "04-projects-section.png"))

            # Dark mode screenshot at top of homepage
            page.evaluate("window.scrollTo(0, 0)")
            page.click("#theme-toggle")
            page.wait_for_timeout(200)
            page.screenshot(path=str(SCREENSHOT_DIR / "15-dark-mode.png"))
            page.click("#theme-toggle")

            # Collect genuine browser performance & DOM accessibility summary
            audit_metrics = page.evaluate(
                """() => {
                    const nav = performance.getEntriesByType('navigation')[0];
                    const resources = performance.getEntriesByType('resource').map(r => ({
                        name: r.name.split('/').pop(),
                        type: r.initiatorType,
                        transferSize: r.transferSize,
                        durationMs: Math.round(r.duration)
                    }));
                    const imgs = Array.from(document.querySelectorAll('img'));
                    const missingAlt = imgs.filter(i => !i.hasAttribute('alt')).length;
                    const h1Count = document.querySelectorAll('h1').length;
                    const skipLinks = document.querySelectorAll('.skip-link').length;
                    return {
                        url: window.location.href,
                        domContentLoadedMs: Math.round(nav.domContentLoadedEventEnd),
                        loadEventMs: Math.round(nav.loadEventEnd),
                        totalResourceTransferBytes: resources.reduce((s, r) => s + (r.transferSize || 0), 0),
                        resources,
                        h1Count,
                        imageCount: imgs.length,
                        imagesMissingAlt: missingAlt,
                        skipLinkCount: skipLinks
                    };
                }"""
            )
            audit_metrics["consoleErrorCount"] = len(console_errors)
            (TEST_OUTPUT_DIR / "browser-performance-audit.json").write_text(
                json.dumps(audit_metrics, indent=2),
                encoding="utf-8",
            )
            ctx.close()

            # 2. Mobile responsive screenshot (375 x 812)
            mob_ctx = browser.new_context(viewport={"width": 375, "height": 812})
            mob_page = mob_ctx.new_page()
            mob_page.goto(base_url, wait_until="networkidle")
            mob_page.screenshot(path=str(SCREENSHOT_DIR / "13-mobile-responsive-website.png"))
            mob_ctx.close()

            # 3. Tablet responsive screenshot (768 x 1024)
            tab_ctx = browser.new_context(viewport={"width": 768, "height": 1024})
            tab_page = tab_ctx.new_page()
            tab_page.goto(base_url, wait_until="networkidle")
            tab_page.screenshot(path=str(SCREENSHOT_DIR / "14-tablet-responsive-website.png"))
            tab_ctx.close()

            # 4. Student Task Manager initial + populated functionality screenshots
            tm_ctx = browser.new_context(viewport={"width": 1366, "height": 900})
            tm_page = tm_ctx.new_page()
            tm_url = urljoin(base_url, "projects/student-task-manager/index.html")
            tm_page.goto(tm_url, wait_until="networkidle")
            tm_page.screenshot(path=str(SCREENSHOT_DIR / "10-student-task-manager.png"))

            tm_page.click("#load-demo-btn")
            tm_page.wait_for_timeout(150)
            tm_page.screenshot(path=str(SCREENSHOT_DIR / "11-task-manager-functionality.png"))
            tm_ctx.close()

            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    print("Captured Playwright browser screenshots and audit metrics successfully.")


if __name__ == "__main__":
    capture_all()
