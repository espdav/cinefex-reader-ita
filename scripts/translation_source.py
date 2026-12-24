#!/usr/bin/env python3
"""Extract authorized native ReadingView text into deterministic translation units.

This module is read-only. It never fetches remote sources, performs OCR, or writes
translation records. Native HTML is accepted only from the issue-local asset
whose byte length and CRC32 match the article metadata in reading.js.
"""
from __future__ import annotations

import json
import zlib
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterator
from urllib.parse import urlparse


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict[str, str] | None = None, parent: "Node | None" = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: list[Node | str] = []
        self.parent = parent


class TreeParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag.lower(), {str(k).lower(): (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag.lower() not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag.lower(), {str(k).lower(): (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        if data:
            self.stack[-1].children.append(data)


def descendants(node: Node, tag: str | None = None) -> Iterator[Node]:
    for child in node.children:
        if isinstance(child, Node):
            if tag is None or child.tag == tag:
                yield child
            yield from descendants(child, tag)


def has_image(node: Node) -> bool:
    return any(True for _ in descendants(node, "img"))


def is_image_group(node: Node) -> bool:
    classes = node.attrs.get("class", "").split()
    return (node.tag == "figure" and has_image(node)) or (
        node.tag == "div" and any(name.startswith("img-group") for name in classes) and has_image(node)
    )


EXTRA_TEXT_BLOCKS = {"h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "li",
                     "dt", "dd", "td", "th", "strong", "b", "em", "span", "a", "div"}


def has_ancestor_in(node: Node, roots: set[Node], stop: Node) -> bool:
    parent = node.parent
    while parent is not None and parent is not stop:
        if parent in roots:
            return True
        parent = parent.parent
    return False


def assert_no_unclassified_text(page: Node, issue: int, ref: str, captured: set[Node]) -> None:
    """Fail closed if visible text is outside supported editorial blocks."""
    for node in [page, *descendants(page)]:
        if node in captured or node.tag in {"script", "style", "articletitle", "p"} or is_image_group(node):
            continue
        if node in captured or has_ancestor_in(node, captured, page):
            continue
        parent = node.parent
        supported = False
        while parent is not None and parent is not page:
            if parent.tag in {"articletitle", "p"} or is_image_group(parent):
                supported = True
                break
            parent = parent.parent
        if supported:
            continue
        direct_text = "".join(child for child in node.children if isinstance(child, str))
        if direct_text.strip():
            sample = " ".join(direct_text.split())[:80]
            raise ValueError(
                f"Issue {issue} page {ref}: unsupported visible text in <{node.tag}>: {sample!r}"
            )


def text_content(node: Node) -> str:
    pieces: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            pieces.append(child)
        elif child.tag == "img":
            continue
        elif child.tag == "br":
            pieces.append("\n")
        else:
            pieces.append(text_content(child))
    lines = []
    for line in "".join(pieces).replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        value = " ".join(line.split())
        lines.append(value)
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    result = "\n".join(lines)
    while "\n\n\n" in result:
        result = result.replace("\n\n\n", "\n\n")
    return result


def assignment(path: Path, variable: str) -> dict:
    text = path.read_text(encoding="utf-8")
    marker = f"window.{variable}="
    if marker not in text:
        raise ValueError(f"{path}: missing {marker}")
    raw = text.split(marker, 1)[1].strip()
    if raw.endswith(";"):
        raw = raw[:-1]
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid {variable} JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: {variable} must be an object")
    return value


def extract_native_article(root: Path, issue: int, article: dict) -> dict:
    """Return source text grouped by Reader page, paragraph, and image caption."""
    if not isinstance(article, dict) or article.get("format") != "native":
        raise ValueError(f"Issue {issue}: only native ReadingView articles are supported")
    source = article.get("source")
    refs = article.get("refs")
    expected_bytes = article.get("sourceBytes")
    expected_crc = article.get("sourceCrc")
    if not isinstance(source, str) or not source or not isinstance(refs, list) or not refs:
        raise ValueError(f"Issue {issue} article {article.get('id')}: incomplete source/ref metadata")
    if isinstance(expected_bytes, bool) or not isinstance(expected_bytes, int) or expected_bytes <= 0:
        raise ValueError(f"Issue {issue} article {article.get('id')}: invalid sourceBytes")
    if isinstance(expected_crc, bool) or not isinstance(expected_crc, int) or not 0 <= expected_crc <= 0xFFFFFFFF:
        raise ValueError(f"Issue {issue} article {article.get('id')}: invalid sourceCrc")

    filename = Path(urlparse(source).path).name
    if not filename or filename in (".", "..") or "/" in filename or "\\" in filename:
        raise ValueError(f"Issue {issue} article {article.get('id')}: unsafe native source filename")
    relative = Path("issues") / str(issue) / "assets" / filename
    path = root / relative
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ValueError(f"{relative}: authorized local ReadingView source unavailable: {exc}") from exc
    actual_crc = zlib.crc32(data) & 0xFFFFFFFF
    if len(data) != expected_bytes or actual_crc != expected_crc:
        raise ValueError(
            f"{relative}: source integrity mismatch "
            f"(bytes {len(data)}/{expected_bytes}, CRC32 {actual_crc}/{expected_crc})"
        )
    try:
        document = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{relative}: native source is not valid UTF-8") from exc

    parser = TreeParser()
    parser.feed(document)
    parser.close()
    all_pages = list(descendants(parser.root, "page"))
    by_ref: dict[str, Node] = {}
    for page in all_pages:
        ref = page.attrs.get("page-num", "")
        if not ref or ref in by_ref:
            raise ValueError(f"{relative}: missing or duplicate page-num {ref!r}")
        by_ref[ref] = page

    normalized_refs = [str(ref) for ref in refs]
    if len(normalized_refs) != len(set(normalized_refs)):
        raise ValueError(f"Issue {issue} article {article.get('id')}: duplicate page refs")
    missing = [ref for ref in normalized_refs if ref not in by_ref]
    if missing:
        raise ValueError(f"Issue {issue} article {article.get('id')}: source pages missing: {', '.join(missing)}")

    output_pages = []
    for ref in normalized_refs:
        page = by_ref[ref]
        title_nodes = list(descendants(page, "articletitle"))
        if len(title_nodes) > 1:
            raise ValueError(f"Issue {issue} page {ref}: multiple articleTitle elements")
        heading = text_content(title_nodes[0]) if title_nodes else ""

        groups = [node for node in descendants(page) if is_image_group(node)]
        outer_groups = [
            node for node in groups
            if not any(is_image_group(parent) for parent in ancestors(node, page))
        ]
        captions = [value for group in outer_groups if (value := text_content(group)).strip()]
        footer_nodes = [node for node in descendants(page, "div") if "footer" in node.attrs.get("class", "").split()]
        footers = [text_content(node) for node in footer_nodes]

        paragraphs = []
        captured_blocks: set[Node] = set(footer_nodes)
        for block in descendants(page):
            if block in captured_blocks or has_ancestor_in(block, captured_blocks, page):
                continue
            if block.tag == "p":
                if any(is_image_group(parent) for parent in ancestors(block, page)):
                    continue
                value = text_content(block)
                if value:
                    paragraphs.append(value)
                    captured_blocks.add(block)
                continue
            if block.tag not in EXTRA_TEXT_BLOCKS or is_image_group(block) or any(
                parent.tag in {"p", "articletitle"} or is_image_group(parent)
                for parent in ancestors(block, page)
            ) or has_ancestor_in(block, captured_blocks, page):
                continue
            if block.tag == "div":
                if any(
                    child.tag in {"p", "articletitle", "section", "h1", "h2", "h3", "h4", "h5", "h6"}
                    or is_image_group(child)
                    for child in descendants(block)
                ):
                    continue
            value = text_content(block)
            if value:
                paragraphs.append(value)
                captured_blocks.add(block)

        assert_no_unclassified_text(page, issue, ref, captured_blocks)

        # Image-only pages with no visible caption contain nothing to translate.
        # Keep the original page/images in Reader, but do not require an empty record.
        if not heading and not paragraphs and not any(value.strip() for value in captions) and not any(value.strip() for value in footers):
            continue
        output_pages.append({
            "page": ref,
            "source_heading": heading,
            "paragraphs": paragraphs,
            "captions": captions,
            "footers": footers,
        })

    return {
        "issue": issue,
        "article_id": str(article.get("id", "")),
        "source_file": relative.as_posix(),
        "pages": output_pages,
    }


def ancestors(node: Node, stop: Node) -> Iterator[Node]:
    parent = node.parent
    while parent is not None and parent is not stop:
        yield parent
        parent = parent.parent


def extract_issue_native_sources(root: Path, issue: int) -> list[dict]:
    config_path = root / "issues" / str(issue) / "reading.js"
    config = assignment(config_path, "CINEFEX_READING")
    if config.get("issue") != issue or not isinstance(config.get("articles"), list):
        raise ValueError(f"{config_path}: invalid issue/article structure")
    articles = [article for article in config["articles"] if article.get("format") == "native"]
    if len(articles) != len(config["articles"]):
        raise ValueError(f"Issue {issue}: mixed/non-native formats require a format-specific extractor")
    if not articles:
        raise ValueError(f"Issue {issue}: no native articles")
    extracted=[extract_native_article(root, issue, article) for article in articles]
    if not any(article["pages"] for article in extracted):
        raise ValueError(f"Issue {issue}: no translatable editorial text found in authorized native sources")
    return extracted
