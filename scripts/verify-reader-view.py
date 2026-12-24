#!/usr/bin/env python3
"""Repository-wide static audit for Cinefex Reader article loading."""
from __future__ import annotations

import json
import re
import sys
import zlib
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ERRORS: list[str] = []
SUMMARY = {"issues": 0, "articles": 0, "indexed": 0, "interactive": 0, "native": 0, "mank": 0}


def fail(message: str) -> None:
    ERRORS.append(message)


def assignment(path: Path, name: str):
    if not path.is_file():
        fail(f"Missing {path.relative_to(ROOT)}")
        return None
    source = path.read_text(encoding="utf-8")
    marker = f"window.{name}="
    if marker not in source:
        fail(f"{path.relative_to(ROOT)}: missing {marker}")
        return None
    raw = source.split(marker, 1)[1].strip()
    if raw.endswith(";"):
        raw = raw[:-1]
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)}: invalid JSON assignment ({exc})")
        return None


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            src = dict(attrs).get("src")
            if src:
                self.sources.append(src)


def load_index(issue: int):
    path = ROOT / "assets/data/search/text" / f"{issue}.js"
    if not path.is_file():
        fail(f"Issue {issue}: indexed/search text corpus is missing")
        return {}
    source = path.read_text(encoding="utf-8")
    match = re.search(
        rf'CinefexSearchData\.register\(\s*["\']text/{issue}["\']\s*,\s*(\{{.*\}})\s*\)\s*;',
        source,
        re.S,
    )
    if not match:
        fail(f"Issue {issue}: search text corpus has no valid register() payload")
        return {}
    try:
        payload = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        fail(f"Issue {issue}: search text corpus JSON is invalid ({exc})")
        return {}
    return {str(row[0]): str(row[2]) for row in payload.get("pages", []) if len(row) >= 3}


def check_part(issue: int, article_id: str, part: dict, pages: dict[str, str], checksums: dict):
    ref = str(part.get("index", ""))
    if not ref:
        return
    if ref not in pages:
        fail(f"Issue {issue} article {article_id}: index page {ref} is absent from text corpus")
        return
    if ref not in checksums:
        fail(f"Issue {issue} article {article_id}: index page {ref} has no declared CRC32")
    start, end = part.get("start"), part.get("end")
    if start is not None and end is not None:
        if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end < start or end > len(pages[ref]):
            fail(f"Issue {issue} article {article_id}: invalid text range {ref}:{start}-{end}")
    for patch in part.get("patches", []):
        if not isinstance(patch, list) or len(patch) != 3:
            fail(f"Issue {issue} article {article_id}: malformed patch on index page {ref}")
            continue
        a, b = patch[:2]
        if not isinstance(a, int) or not isinstance(b, int) or a < 0 or b < a:
            fail(f"Issue {issue} article {article_id}: invalid patch range on index page {ref}")


def main() -> int:
    shared_reader = (ROOT / "assets/js/reader-content.js").read_text(encoding="utf-8")
    indexed_renderer = (ROOT / "assets/js/indexed-content.js").read_text(encoding="utf-8")
    reading_runtime = (ROOT / "assets/js/reading-view.js").read_text(encoding="utf-8")

    if "CinefexIndexedContent.render(article, prose, figure, mark, extra);" not in shared_reader:
        fail("Shared renderer does not pass the complete extra object to CinefexIndexedContent")
    if "CinefexInteractiveContent.render(doc, article, prose, figure, mark, extra);" not in shared_reader:
        fail("Shared renderer does not pass the complete extra object to CinefexInteractiveContent")
    if "const data = extra.index;" not in indexed_renderer or "extra.translations" not in indexed_renderer:
        fail("Indexed renderer no longer consumes the expected extra.index/extra.translations contract")
    if "index, translations" not in reading_runtime or "documents:" not in reading_runtime:
        fail("Reading runtime no longer supplies index, translations, and extra source documents")
    local_source = reading_runtime.find("fetch(localURL")
    external_source = reading_runtime.find("fetch(article.source")
    if local_source < 0 or external_source < 0 or local_source > external_source:
        fail("Native Reader View must try the fork-local HTML before the declared external source")
    if "console.error('Cinefex Reader: article load failed'" not in reading_runtime:
        fail("Article-load failures are not logged with issue/article context")

    for issue in range(1, 173):
        folder = ROOT / "issues" / str(issue)
        issue_data = assignment(folder / "data.js", "ISSUE")
        config = assignment(folder / "reading.js", "CINEFEX_READING")
        page = folder / "index.html"
        if issue_data is None or config is None:
            continue
        SUMMARY["issues"] += 1
        if issue_data.get("issue") != issue or config.get("issue") != issue:
            fail(f"Issue {issue}: data/config issue number mismatch")
        issue_pages = issue_data.get("pages")
        if not isinstance(issue_pages, list) or not issue_pages:
            fail(f"Issue {issue}: issue data has no pages")
            continue
        if not page.is_file():
            fail(f"Issue {issue}: index.html is missing")
            continue

        parser = Scripts()
        parser.feed(page.read_text(encoding="utf-8"))
        sources = parser.sources
        names = [src.split("?", 1)[0].rsplit("/", 1)[-1] for src in sources]
        for required in ("reader.js", "reading.js", "reader-content.js", "reading-view.js"):
            if required not in names:
                fail(f"Issue {issue}: missing {required} script")
        try:
            order = [names.index(x) for x in ("reader.js", "reading.js", "reader-content.js", "reading-view.js")]
            if order != sorted(order):
                fail(f"Issue {issue}: Reader View scripts are loaded in the wrong order")
        except ValueError:
            pass

        articles = config.get("articles")
        if not isinstance(articles, list) or not articles:
            fail(f"Issue {issue}: reading config has no articles")
            continue
        needs_index = False
        needs_interactive = False
        corpus = None
        for article in articles:
            SUMMARY["articles"] += 1
            article_id = str(article.get("id", "?"))
            fmt = article.get("format", "mank")
            if fmt not in ("native", "indexed", "interactive", "mank"):
                fail(f"Issue {issue} article {article_id}: unsupported format {fmt!r}")
            SUMMARY[fmt if fmt in SUMMARY else "native"] += 1

            indices = article.get("indices")
            if not isinstance(indices, list) or not indices:
                fail(f"Issue {issue} article {article_id}: missing page indices")
            else:
                if len(indices) != len(set(indices)):
                    fail(f"Issue {issue} article {article_id}: duplicate page indices")
                for index in indices:
                    if not isinstance(index, int) or index < 0 or index >= len(issue_pages):
                        fail(f"Issue {issue} article {article_id}: page index {index!r} is out of range")

            refs = article.get("refs")
            if not isinstance(refs, list) or not refs:
                fail(f"Issue {issue} article {article_id}: missing page refs")

            if fmt != "indexed":
                source = article.get("source")
                if not isinstance(source, str) or not source:
                    fail(f"Issue {issue} article {article_id}: missing source locator")
                if not isinstance(article.get("sourceBytes"), int) or article["sourceBytes"] <= 0:
                    fail(f"Issue {issue} article {article_id}: invalid sourceBytes")
                crc = article.get("sourceCrc")
                if not isinstance(crc, int) or crc < 0 or crc > 0xFFFFFFFF:
                    fail(f"Issue {issue} article {article_id}: invalid sourceCrc")
            if article.get("localOnly"):
                source = article.get("source", "")
                filename = source.split("/")[-1].split("?")[0]
                local = folder / "assets" / filename
                if not local.is_file():
                    fail(f"Issue {issue} article {article_id}: localOnly source is missing at {local.relative_to(ROOT)}")

            if fmt == "indexed":
                needs_index = True
                blocks = article.get("blocks")
                checksums = article.get("indexCrc")
                if not isinstance(blocks, list) or not blocks:
                    fail(f"Issue {issue} article {article_id}: indexed article has no blocks")
                if not isinstance(checksums, dict) or not checksums:
                    fail(f"Issue {issue} article {article_id}: indexed article has no CRC32 map")
                if article.get("needsIndex") is not True:
                    fail(f"Issue {issue} article {article_id}: indexed article does not declare needsIndex")
                if corpus is None:
                    corpus = load_index(issue)
                for ref, expected in (checksums or {}).items():
                    text = corpus.get(str(ref))
                    if text is None:
                        fail(f"Issue {issue} article {article_id}: CRC page {ref} is absent from text corpus")
                    elif zlib.crc32(text.encode("utf-8")) & 0xFFFFFFFF != expected:
                        fail(f"Issue {issue} article {article_id}: CRC32 mismatch for indexed page {ref}")
                for block in blocks or []:
                    for part in block.get("parts", []):
                        check_part(issue, article_id, part, corpus, checksums or {})

            if fmt == "interactive":
                needs_interactive = True
                if not isinstance(article.get("flow"), dict):
                    fail(f"Issue {issue} article {article_id}: interactive article has no flow definition")
                if not isinstance(article.get("source"), str) or not article.get("source"):
                    fail(f"Issue {issue} article {article_id}: interactive source is missing")
                if article.get("flow", {}).get("recipe"):
                    if corpus is None:
                        corpus = load_index(issue)
                    for block in article["flow"]["recipe"]:
                        check_part(issue, article_id, block, corpus, {block.get("index"): block.get("crc")} if block.get("index") else {})

        if needs_index:
            if not any("reader-content.js?v=readerfix4" in src for src in sources):
                fail(f"Issue {issue}: indexed Reader View still references a stale reader-content.js cache key")
            expected_reading_key = "reading-view.js?v=complete3" if issue <= 3 else "reading-view.js?v=complete4"
            if not any(expected_reading_key in src for src in sources):
                fail(f"Issue {issue}: Reader View must reference {expected_reading_key}")
            if not any("reader.js?v=inline3" in src for src in sources):
                fail(f"Issue {issue}: reader router still references a stale reader.js cache key")
            for required in ("indexed-content.js", "search-data.js"):
                if required not in names:
                    fail(f"Issue {issue}: indexed articles require {required}")
        if needs_interactive:
            for required in ("interactive-content.js", "search-data.js"):
                if required not in names:
                    fail(f"Issue {issue}: interactive articles require {required}")

    report = {**SUMMARY, "errors": ERRORS}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
