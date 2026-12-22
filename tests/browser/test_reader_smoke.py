from __future__ import annotations

import json
import os
import time
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright


BASE_URL = os.environ.get("RD13_BASE_URL", "http://127.0.0.1:8765").rstrip("/")
ARTIFACTS = Path(os.environ.get("RD13_ARTIFACTS", "artifacts/rd13-browser"))
ISSUES = (40, 126, 172)


class ReaderLegacySmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)
        cls.results: list[dict] = []

    @classmethod
    def tearDownClass(cls) -> None:
        (ARTIFACTS / "report.json").write_text(
            json.dumps({"suite": "rd13-legacy-smoke-v1", "results": cls.results}, indent=2),
            encoding="utf-8",
        )
        cls.browser.close()
        cls.playwright.stop()

    def _wait_for_composition(self, page, issue: int, stage: str) -> dict:
        page.wait_for_function(
            """() => {
              const frame = document.querySelector('#page');
              const doc = frame?.contentDocument;
              if (!doc || doc.readyState !== 'complete') return false;
              const images = [...doc.querySelectorAll('img[data-media-src]')];
              return doc.querySelector('[role="alert"]') ||
                (images.length > 0 && images.every(img => img.complete && img.naturalWidth > 0));
            }""",
            timeout=90000,
        )
        state = page.evaluate(
            """() => {
              const frame = document.querySelector('#page');
              const doc = frame?.contentDocument;
              const images = [...(doc?.querySelectorAll('img[data-media-src]') || [])];
              return {
                frameUrl: frame?.contentWindow?.location?.href || '',
                documentReady: doc?.readyState || '',
                imageCount: images.length,
                loadedImages: images.filter(img => img.complete && img.naturalWidth > 0).length,
                failedImages: images.filter(img => img.complete && img.naturalWidth === 0).length,
                mediaError: !!doc?.querySelector('[role="alert"]'),
                position: document.querySelector('#position')?.textContent || ''
              };
            }"""
        )
        self.assertFalse(state["mediaError"], f"Issue {issue} {stage}: Reader displayed a media error")
        self.assertGreater(state["imageCount"], 0, f"Issue {issue} {stage}: no declared page images found")
        self.assertEqual(state["loadedImages"], state["imageCount"], f"Issue {issue} {stage}: incomplete image composition")
        self.assertIn(f"/issues/{issue}/pages/", state["frameUrl"])
        return state

    def _run_issue(self, issue: int) -> None:
        context = self.browser.new_context(
            viewport={"width": 1440, "height": 1000},
            service_workers="block",
        )
        page = context.new_page()
        page_errors: list[str] = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        started = time.monotonic()
        result = {"issue": issue, "stages": []}
        try:
            response = page.goto(f"{BASE_URL}/issues/{issue}/index.html", wait_until="domcontentloaded", timeout=60000)
            self.assertIsNotNone(response, f"Issue {issue}: no navigation response")
            self.assertEqual(response.status, 200, f"Issue {issue}: index HTTP status")
            page.locator("#page").wait_for(state="attached", timeout=30000)
            first = self._wait_for_composition(page, issue, "initial")
            result["stages"].append(first)

            next_button = page.locator("#next")
            self.assertTrue(next_button.is_enabled(), f"Issue {issue}: next-page control is disabled")
            old_src = page.locator("#page").get_attribute("src")
            old_position = page.locator("#position").inner_text()
            next_button.click()
            page.wait_for_function(
                "(oldSrc, oldPosition) => document.querySelector('#page')?.getAttribute('src') !== oldSrc && document.querySelector('#position')?.textContent !== oldPosition",
                arg=(old_src, old_position),
                timeout=30000,
            )
            second = self._wait_for_composition(page, issue, "after-next")
            result["stages"].append(second)
            self.assertFalse(page_errors, f"Issue {issue}: uncaught page errors: {page_errors}")
            result["elapsedMs"] = round((time.monotonic() - started) * 1000, 1)
            result["pageErrors"] = page_errors
            self.results.append(result)
        except Exception as error:
            result["error"] = repr(error)
            result["pageErrors"] = page_errors
            try:
                page.screenshot(path=str(ARTIFACTS / f"issue-{issue}-failure.png"), full_page=True)
            except Exception:
                pass
            self.results.append(result)
            raise
        finally:
            context.close()

    def test_issue_40_indexed_legacy(self) -> None:
        self._run_issue(40)

    def test_issue_126_native_legacy(self) -> None:
        self._run_issue(126)

    def test_issue_172_interactive_mank_legacy(self) -> None:
        self._run_issue(172)


if __name__ == "__main__":
    unittest.main(verbosity=2)
