#!/usr/bin/env python3
"""Extract the already reconstructed indexed text using the reviewed Reader mapping.

No OCR, image transcription, or external source is used. Mapping offsets and
patches are applied by the existing Reader View tooling after checksum checks.
"""
from __future__ import annotations

import sys
from pathlib import Path


def _reader_tools(root: Path):
    tools = root / "scripts" / "reader-view"
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    try:
        from common import part_text, read_assignment, read_index, validate
    except ImportError as exc:
        raise ValueError("Reader View indexed-source tooling is unavailable") from exc
    return part_text, read_assignment, read_index, validate


def _join_parts(block: dict, pages: dict, part_text) -> str:
    pieces = []
    for index, part in enumerate(block.get("parts", [])):
        value = part_text(part, pages)
        if index and part.get("join") != "":
            pieces.append(" ")
        pieces.append(value)
    return "".join(pieces).strip()


def extract_issue_indexed_sources(root: Path, issue: int) -> list[dict]:
    if not isinstance(issue, int) or not 11 <= issue <= 40:
        raise ValueError("Indexed extraction is restricted to issues 11–40")
    part_text, read_assignment, read_index, validate = _reader_tools(root)
    config_path = root / "issues" / str(issue) / "reading.js"
    config = read_assignment(config_path)
    if config.get("issue") != issue or not isinstance(config.get("articles"), list):
        raise ValueError(f"{config_path}: invalid indexed issue configuration")
    if not config["articles"] or any(article.get("format") != "indexed" for article in config["articles"]):
        raise ValueError(f"Issue {issue}: mixed or non-indexed formats require a dedicated extractor")

    # This validates all source offsets, correction ranges, page assignments,
    # image URLs/dimensions, and indexed-text CRCs against the existing source.
    validate(config, root)
    indexed_pages = read_index(root, issue)
    source_file = f"assets/data/search/text/{issue}.js"
    output = []

    for article in config["articles"]:
        refs = [str(ref) for ref in article.get("refs", [])]
        if not refs or len(refs) != len(set(refs)):
            raise ValueError(f"Issue {issue} article {article.get('id')}: invalid page refs")
        by_page = {
            ref: {"page": ref, "source_heading": "", "paragraphs": [],
                  "paragraph_types": [], "paragraph_classes": [], "captions": []}
            for ref in refs
        }
        for block in article.get("blocks", []):
            if not isinstance(block, dict):
                raise ValueError(f"Issue {issue} article {article.get('id')}: invalid block")
            ref = str(block.get("ref", ""))
            if ref not in by_page:
                raise ValueError(f"Issue {issue} article {article.get('id')}: block references unknown page {ref}")
            kind = block.get("type")
            value = _join_parts(block, indexed_pages, part_text)
            if kind in ("p", "h2"):
                if not value:
                    continue
                page = by_page[ref]
                page["paragraphs"].append(value)
                page["paragraph_types"].append(kind)
                classes = [name for name in ("credit", "caption", "question") if block.get(name)]
                page["paragraph_classes"].append(classes[0] if classes else "")
            elif kind == "figure":
                # indexed-content.js advances one caption slot for every figure,
                # including figures with no visible caption; preserve empty slots.
                by_page[ref]["captions"].append(value)
            else:
                raise ValueError(f"Issue {issue} article {article.get('id')}: unsupported block type {kind!r}")

        pages = []
        for ref in refs:
            page = by_page[ref]
            if not page["paragraphs"] and not any(caption.strip() for caption in page["captions"]):
                continue
            pages.append(page)
        if not pages:
            raise ValueError(f"Issue {issue} article {article.get('id')}: no translatable indexed text")
        output.append({
            "issue": issue,
            "article_id": str(article.get("id", "")),
            "title": str(article.get("title", "")),
            "author": str(article.get("author", "")),
            "source_file": source_file,
            "pages": pages,
        })
    return output
