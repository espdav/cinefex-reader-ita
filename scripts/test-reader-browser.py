#!/usr/bin/env python3
"""Real-browser smoke test for every configured Reader View article in both locales."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = os.environ.get("CINEFEX_TEST_BASE_URL", "http://127.0.0.1:8765").rstrip("/")
LOCALES = ("en", "it")
ARTICLE_TIMEOUT_MS = int(os.environ.get("CINEFEX_ARTICLE_TIMEOUT_MS", "45000"))
FAILURES: list[dict] = []
ATTEMPTS = {locale: 0 for locale in LOCALES}
LINK_CHECKS = {"anchors": 0, "internal_routes": 0, "external_links": 0}


def issue_numbers() -> list[int]:
    return sorted(int(p.name) for p in (ROOT / "issues").iterdir()
                  if p.is_dir() and p.name.isdigit()
                  and (p / "reading.js").is_file() and (p / "index.html").is_file())


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 1000})
        for locale in LOCALES:
            for issue in issue_numbers():
                page = context.new_page()
                page.add_init_script(
                    "localStorage.setItem('cinefex-language', " + json.dumps(locale) + ");"
                )
                console_errors: list[str] = []
                page.on("pageerror", lambda error: console_errors.append(str(error)))
                url = f"{BASE_URL}/issues/{issue}/index.html?reading=text"
                try:
                    response = page.goto(url, wait_until="domcontentloaded", timeout=120000)
                    if response is None or response.status >= 400:
                        FAILURES.append({"issue": issue, "locale": locale,
                                         "article": None, "phase": "issue navigation",
                                         "error": f"HTTP {response.status if response else 'no response'}"})
                        page.close()
                        continue
                    page.wait_for_function(
                        "() => window.CINEFEX_READING && window.CinefexReader && window.CinefexReadingView",
                        timeout=30000,
                    )
                    articles = page.evaluate("window.CINEFEX_READING.articles")
                    pages = page.evaluate("window.ISSUE.pages")
                    for article in articles:
                        article_id = str(article.get("id", "?"))
                        indices = article.get("indices") or []
                        if not indices:
                            FAILURES.append({"issue": issue, "locale": locale,
                                             "article": article_id, "phase": "configuration",
                                             "error": "No page indices"})
                            continue
                        index = indices[0]
                        ref = pages[index]["ref"]
                        ATTEMPTS[locale] += 1
                        page.evaluate("(index) => window.CinefexReader.show(index, 'none')", index)
                        try:
                            page.wait_for_function(
                                """() => {
                                  const status = document.querySelector('.article-status');
                                  const prose = document.querySelector('.article-prose');
                                  return (status && !status.hidden && /could not load/i.test(status.textContent))
                                    || (status && status.hidden && prose?.querySelector('.article-end'));
                                }""",
                                timeout=ARTICLE_TIMEOUT_MS,
                            )
                        except PlaywrightTimeoutError:
                            FAILURES.append({"issue": issue, "locale": locale,
                                             "article": article_id, "ref": ref,
                                             "phase": "render timeout",
                                             "error": "Reader View did not finish loading"})
                            continue
                        result = page.evaluate("""() => ({
                          statusHidden: document.querySelector('.article-status')?.hidden,
                          status: document.querySelector('.article-status')?.textContent,
                          title: document.querySelector('.article-title h1')?.textContent,
                          end: !!document.querySelector('.article-prose .article-end'),
                          textLength: document.querySelector('.article-prose')?.innerText?.trim().length || 0
                        })""")
                        if not result["statusHidden"] or not result["end"] or not result["textLength"]:
                            FAILURES.append({"issue": issue, "locale": locale,
                                             "article": article_id, "ref": ref,
                                             "phase": "render result", "error": result})
                        links = page.evaluate("""() => {
                          const anchors = [...document.querySelectorAll('.article-prose a')];
                          const internal = anchors.filter(a => /^(?:ns:\/\/|reader:\/\/state\/|mailto:)/i.test(a.getAttribute('href') || ''));
                          const external = anchors.filter(a => /^https?:\/\//i.test(a.getAttribute('href') || ''));
                          const malformed = internal.filter(a => a.dataset.readerRoute !== 'true');
                          const badExternal = external.filter(a => a.target !== '_blank' || !a.rel.includes('noopener'));
                          let routeProbe = true;
                          const routed = internal.find(a => /^(?:ns:\/\/(?:Page|Video)\/|reader:\/\/state\/)/i.test(a.getAttribute('href') || ''));
                          if (routed) {
                            const href = routed.getAttribute('href');
                            window.__readerRouteProbe = [];
                            const original = window.CinefexReaderRoute;
                            window.CinefexReaderRoute = value => window.__readerRouteProbe.push(value);
                            routed.click();
                            routeProbe = window.__readerRouteProbe[0] === href;
                            window.CinefexReaderRoute = original;
                          }
                          return {anchors: anchors.length, internal: internal.length, external: external.length,
                                  malformed: malformed.length, badExternal: badExternal.length, routeProbe,
                                  routerAvailable: typeof window.CinefexReaderRoute === 'function'};
                        }""")
                        LINK_CHECKS["anchors"] += links["anchors"]
                        LINK_CHECKS["internal_routes"] += links["internal"]
                        LINK_CHECKS["external_links"] += links["external"]
                        if links["malformed"] or links["badExternal"] or not links["routeProbe"] or not links["routerAvailable"]:
                            FAILURES.append({"issue": issue, "locale": locale, "article": article_id,
                                             "ref": ref, "phase": "article links", "error": links})
                    if console_errors:
                        FAILURES.append({"issue": issue, "locale": locale,
                                         "article": None, "phase": "browser exceptions",
                                         "error": console_errors[:10]})
                except Exception as error:
                    FAILURES.append({"issue": issue, "locale": locale,
                                     "article": None, "phase": "issue setup",
                                     "error": str(error)})
                finally:
                    page.close()
        browser.close()
    print(json.dumps({"articles_tested_per_locale": ATTEMPTS,
                      "article_load_attempts": sum(ATTEMPTS.values()),
                      "article_links": LINK_CHECKS,
                      "failures": len(FAILURES), "details": FAILURES},
                     ensure_ascii=False, indent=2))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
