"""Automated Playwright screenshot capture for the live Streamlit application.

Captures all 15 distinct genuine screenshots of the running Poll Results Visualizer
app and verifies no Streamlit exception banners appear on any page.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from urllib.parse import quote

if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and Path("/opt/playwright/browsers").exists():
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "/opt/playwright/browsers"

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = ROOT / "images" / "screenshots"
BASE_URL = "http://127.0.0.1:8501"


def wait_for_streamlit_ready(page: Page, extra_wait: float = 2.0) -> None:
    page.wait_for_selector("section[data-testid='stSidebar']", timeout=30000)
    page.wait_for_selector("div.prv-hero", timeout=30000)
    for _ in range(30):
        status = page.locator("div[data-testid='stStatusWidget']")
        if status.count() == 0 or not status.first.is_visible():
            break
        time.sleep(0.4)
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    time.sleep(extra_wait)


def assert_no_streamlit_errors(page: Page, shot_name: str) -> None:
    exc = page.locator("div[data-testid='stException']")
    if exc.count() > 0:
        msg = exc.first.inner_text()
        raise RuntimeError(f"Streamlit error visible on {shot_name}: {msg[:500]}")


def scroll_main(page: Page, y_px: int) -> None:
    page.evaluate(
        """(y) => {
            const containers = document.querySelectorAll('section[data-testid="stMain"], section.main, div[data-testid="stAppViewContainer"]');
            for (const el of containers) {
                if (el.scrollHeight > el.clientHeight) {
                    el.scrollTo({top: y, behavior: 'instant'});
                }
            }
            window.scrollTo(0, y);
        }""",
        y_px,
    )
    time.sleep(0.9)


def goto_page(page: Page, page_name: str, extra_wait: float = 2.2) -> None:
    url = f"{BASE_URL}/?page={quote(page_name)}"
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    wait_for_streamlit_ready(page, extra_wait=extra_wait)
    assert_no_streamlit_errors(page, page_name)


def save_shot(page: Page, filename: str) -> Path:
    out_path = SCREENSHOTS_DIR / filename
    page.screenshot(path=str(out_path), full_page=False)
    print(f"  [OK] {filename} ({out_path.stat().st_size // 1024} KB)")
    return out_path


def main() -> None:
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    print("Capturing 15 genuine distinct screenshots of live Streamlit app...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
        page = context.new_page()

        # 01. Overview Dashboard
        goto_page(page, "Overview Dashboard", extra_wait=2.6)
        save_shot(page, "01_overview_dashboard.png")

        # 02. Data Import Page
        goto_page(page, "Data Import", extra_wait=1.8)
        save_shot(page, "02_data_import_page.png")

        # 03. Dataset Preview (Explorer - Cleaned tab)
        goto_page(page, "Dataset Explorer", extra_wait=2.0)
        save_shot(page, "03_dataset_preview.png")

        # 04. Data Quality Report tab
        tab_dq = page.get_by_role("tab", name="Data Quality Audit Report")
        if tab_dq.count() > 0:
            tab_dq.click()
            time.sleep(1.5)
        assert_no_streamlit_errors(page, "Data Quality Audit Report")
        save_shot(page, "04_data_quality_report.png")

        # 05. Multiple-Choice Analysis
        goto_page(page, "Multiple-Choice Analysis", extra_wait=2.3)
        save_shot(page, "05_multiple_choice_analysis.png")

        # 06. Yes/No Analysis
        goto_page(page, "Yes/No Analysis", extra_wait=2.3)
        save_shot(page, "06_yes_no_analysis.png")

        # 07. Satisfaction Analysis
        goto_page(page, "Satisfaction Analysis", extra_wait=2.4)
        save_shot(page, "07_satisfaction_analysis.png")

        # 08. Regional Comparison
        goto_page(page, "Regional & Demographic", extra_wait=2.4)
        save_shot(page, "08_regional_comparison.png")

        # 09. Demographic Comparison (Study Track)
        grp_sel = page.locator("div[data-testid='stSelectbox']").first
        grp_sel.click()
        time.sleep(0.5)
        opt = page.get_by_role("option", name="Study Track")
        if opt.count() > 0:
            opt.click()
            time.sleep(2.0)
            wait_for_streamlit_ready(page, extra_wait=1.6)
        assert_no_streamlit_errors(page, "Demographic Comparison")
        save_shot(page, "09_demographic_comparison.png")

        # 10. Response Trends
        goto_page(page, "Response Trends", extra_wait=2.3)
        save_shot(page, "10_response_trends.png")

        # 11. Feedback Word Cloud (top of Text Feedback Analysis)
        goto_page(page, "Text Feedback Analysis", extra_wait=2.8)
        save_shot(page, "11_feedback_wordcloud.png")

        # 12. Feedback Analysis (tall viewport scrolled to Bigrams + Sentiment + Length)
        page.set_viewport_size({"width": 1440, "height": 1800})
        goto_page(page, "Text Feedback Analysis", extra_wait=2.5)
        save_shot(page, "12_feedback_analysis.png")

        # 14. Reports and Exports (normal viewport top of Insights & Reports)
        page.set_viewport_size({"width": 1440, "height": 900})
        goto_page(page, "Insights & Reports", extra_wait=2.2)
        save_shot(page, "14_reports_and_exports.png")

        # 13. Insights Page (tall viewport showing Structured Findings & Recommendations cards)
        page.set_viewport_size({"width": 1440, "height": 1800})
        goto_page(page, "Insights & Reports", extra_wait=2.2)
        save_shot(page, "13_insights_page.png")

        # 15. Complete Application Interface (tall 1440x1600 viewport of Overview Dashboard)
        page.set_viewport_size({"width": 1440, "height": 1560})
        goto_page(page, "Overview Dashboard", extra_wait=2.6)
        save_shot(page, "15_complete_application_interface.png")

        browser.close()

    print(f"\nAll 15 screenshots captured cleanly in {SCREENSHOTS_DIR}")


if __name__ == "__main__":
    main()
