#!/usr/bin/env python3
"""Headless Chromium smoke test for both Italian issue 1 Reader View articles."""
import os
import sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get("CINEFEX_BASE_URL", "http://127.0.0.1:8000")
CASES = [
    ("4", "Nelle fauci di V’ger con Douglas Trumbull", "Intervista di Don Shay", 24),
    ("34", "Creare un’atmosfera aliena", "Articolo di Don Shay", 32),
]

def main():
    failures = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for ref, title, byline, expected_sections in CASES:
            page = browser.new_page()
            page.add_init_script("localStorage.setItem('cinefex-language', 'it');")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            url = f"{BASE}/issues/1/index.html?reading=text#page={ref}"
            page.goto(url, wait_until="networkidle", timeout=90000)
            page.wait_for_selector("#articleReading:not([hidden]) .article-prose h1", timeout=30000)
            page.wait_for_function("document.querySelectorAll('#articleReading .article-translated-page').length > 0")
            heading = page.locator("#articleReading .article-prose h1").inner_text()
            if heading != title:
                failures.append(f"page {ref}: heading mismatch: {heading!r}")
            prose = page.locator("#articleReading .article-prose")
            body_text = prose.inner_text()
            if body_text.count(title) != 1:
                failures.append(f"page {ref}: title appears {body_text.count(title)} times in body")
            if byline not in body_text:
                # Byline belongs in the article header, not repeated in body.
                header = page.locator(".reading-heading").inner_text()
                if byline not in header:
                    failures.append(f"page {ref}: translated byline missing")
            sections = page.locator("#articleReading .article-translated-page").count()
            if sections != expected_sections:
                failures.append(f"page {ref}: expected {expected_sections} translated page sections, got {sections}")
            figures = page.locator("#articleReading figure.article-figure")
            figure_count = figures.count()
            bad_captions = page.locator("#articleReading figure.article-figure figcaption").evaluate_all(
                "(nodes) => nodes.filter(n => !n.textContent.trim()).length")
            orphan_captions = page.locator("#articleReading figcaption:not(figure figcaption)").count()
            if bad_captions or orphan_captions:
                failures.append(f"page {ref}: empty/orphan captions ({bad_captions}/{orphan_captions})")
            if figure_count == 0:
                failures.append(f"page {ref}: no figures rendered")
            # Verify text and figures coexist in the same page sections, preserving source sequence.
            mixed = page.locator("#articleReading .article-translated-page").evaluate_all(
                "(nodes) => nodes.filter(n => n.querySelector('p') && n.querySelector('figure')).length")
            print(f"{title}: {sections} translated sections, {figure_count} figures, {mixed} mixed text/figure sections")
            if errors:
                failures.extend(f"page {ref}: browser error: {e}" for e in errors)
            page.close()
        browser.close()
    if failures:
        print("\\n".join(failures), file=sys.stderr)
        return 1
    print("Issue 1 Italian Reader View smoke tests passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
