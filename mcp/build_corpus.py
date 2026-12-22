#!/usr/bin/env python3
"""Build a read-only English corpus for the Cinefex remote MCP prototype.

Inputs are existing repository data only:
- assets/data/search/text/<issue>.js
- issues/<issue>/reading.js
- assets/data/catalog.js

This script does not perform OCR, download source files, or read Italian translations.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

REPO_URL = "https://espdav.github.io/cinefex-reader-ita"
STOP = set("""the a an and or of to in on at by for with from as is was were be been are it its this that these those
he she they his her their we our you your i me my not no but so if then than there here which who whom what when where
how all any each also into over out up down about after before more most such only own same can could would should will
just very had has have do did does one two""".split())


def load_assigned_json(path: Path, pattern: str, description: str):
    raw = path.read_text(encoding="utf-8")
    match = re.search(pattern, raw, flags=re.DOTALL)
    if not match:
        raise ValueError(f"Cannot parse {description}: {path}")
    return json.loads(match.group(1))


def load_catalog(root: Path):
    path = root / "assets/data/catalog.js"
    return load_assigned_json(
        path, r"window\.CATALOG\s*=\s*(\[.*\])\s*;\s*$", "catalog"
    )


def load_issue_text(path: Path):
    return load_assigned_json(
        path,
        r'CinefexSearchData\.register\(\s*"text/\d+"\s*,\s*(\{.*\})\s*\)\s*;\s*$',
        "indexed English page text",
    )


def load_reading(path: Path):
    return load_assigned_json(
        path, r"window\.CINEFEX_READING\s*=\s*(\{.*\})\s*;\s*$", "reading metadata"
    )


def normalize_tokens(text: str):
    folded = "".join(
        char for char in unicodedata.normalize("NFKD", text.lower())
        if not unicodedata.combining(char)
    )
    return [
        word for word in re.findall(r"[a-z0-9]+", folded)
        if len(word) > 1 and word not in STOP
    ]


def article_page_map(reading: dict, pages: list):
    mapped = {}
    articles = []
    for article in reading.get("articles", []):
        indices = article.get("indices")
        if not isinstance(indices, list):
            refs = {str(ref) for ref in article.get("refs", [])}
            indices = [i for i, row in enumerate(pages) if str(row[0]) in refs]
        article_id = str(article.get("id", ""))
        if not article_id:
            raise ValueError(f"Issue {reading.get('issue')}: article without stable id")
        entry = {
            "id": article_id,
            "title": str(article.get("title", "")),
            "author": str(article.get("author", "")),
            "pageRefs": [],
        }
        articles.append(entry)
        for index in indices:
            if not isinstance(index, int) or index < 0 or index >= len(pages):
                raise ValueError(
                    f"Issue {reading.get('issue')}: invalid page index {index!r}"
                )
            if index in mapped and mapped[index] != entry:
                raise ValueError(
                    f"Issue {reading.get('issue')}: page index {index} maps to multiple articles"
                )
            mapped[index] = entry
    return mapped, articles


def build_corpus(root: Path, output: Path, strict: bool = False):
    catalog = load_catalog(root)
    catalog_by_issue = {int(row["issue"]): row for row in catalog}
    missing_text, missing_reading, unmapped = [], [], []
    issue_records = {}
    postings = defaultdict(set)
    total_pages = 0
    total_terms = set()

    for issue in sorted(catalog_by_issue):
        text_path = root / "assets/data/search/text" / f"{issue}.js"
        reading_path = root / "issues" / str(issue) / "reading.js"
        if not text_path.is_file():
            missing_text.append(issue)
            continue
        if not reading_path.is_file():
            missing_reading.append(issue)
            continue

        text_data = load_issue_text(text_path)
        reading = load_reading(reading_path)
        if int(reading.get("issue", -1)) != issue:
            raise ValueError(f"Issue {issue}: reading.js issue number mismatch")
        rows = text_data.get("pages", [])
        page_map, articles = article_page_map(reading, rows)
        issue_pages = []
        year_match = re.search(r"\b(19|20)\d{2}\b", str(catalog_by_issue[issue].get("date", "")))
        year = int(year_match.group(0)) if year_match else None

        for index, row in enumerate(rows):
            if index not in page_map:
                continue
            if not isinstance(row, list) or len(row) < 3:
                raise ValueError(f"Issue {issue}: malformed page row at index {index}")
            ref, label, page_text = str(row[0]), str(row[1]), str(row[2]).strip()
            if not page_text:
                continue
            article = page_map[index]
            page_id = issue * 1000 + index
            page = {
                "id": page_id,
                "issue": issue,
                "year": year,
                "index": index,
                "ref": ref,
                "page": ref,
                "label": label,
                "articleId": article["id"],
                "articleTitle": article["title"],
                "author": article["author"],
                "text": page_text,
                "readerUrl": f"{REPO_URL}/issues/{issue}/index.html?reading=text#page={quote(ref, safe='')}",
            }
            issue_pages.append(page)
            article["pageRefs"].append(ref)
            for word in set(normalize_tokens(page_text)):
                postings[word].add(page_id)
                total_terms.add(word)
            total_pages += 1

        if not issue_pages:
            unmapped.append(issue)
            continue
        issue_records[issue] = {
            "issue": issue,
            "date": catalog_by_issue[issue].get("date", text_data.get("date", "")),
            "year": year,
            "articles": articles,
            "pages": issue_pages,
        }

    if strict and (missing_text or missing_reading or unmapped):
        raise ValueError(
            "Incomplete corpus inputs: "
            f"missing text={missing_text}, missing reading={missing_reading}, "
            f"without mapped article pages={unmapped}"
        )

    temp_parent = output.parent
    temp_parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="cinefex-mcp-", dir=temp_parent))
    try:
        (temp_dir / "issues").mkdir()
        (temp_dir / "words").mkdir()
        for issue, record in issue_records.items():
            (temp_dir / "issues" / f"{issue}.json").write_text(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        shards = defaultdict(dict)
        for word, page_ids in postings.items():
            shards[word[:2]][word] = sorted(page_ids)
        for shard, words in shards.items():
            (temp_dir / "words" / f"{shard}.json").write_text(
                json.dumps(words, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        meta = {
            "schemaVersion": 1,
            "source": "existing English search index and reading metadata",
            "language": "en",
            "issues": {
                str(issue): {
                    "date": record["date"],
                    "year": record["year"],
                    "pageCount": len(record["pages"]),
                    "articles": [
                        {"id": a["id"], "title": a["title"], "author": a["author"]}
                        for a in record["articles"]
                    ],
                }
                for issue, record in issue_records.items()
            },
            "issueCount": len(issue_records),
            "pageCount": total_pages,
            "termCount": len(total_terms),
            "shards": sorted(shards),
            "missingTextIssues": missing_text,
            "missingReadingIssues": missing_reading,
            "unmappedIssues": unmapped,
            "version": os.environ.get("GITHUB_SHA", "local"),
        }
        (temp_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )

        if output.exists():
            shutil.rmtree(output)
        temp_dir.replace(output)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    output = args.output or (args.root / "build/mcp-corpus")
    meta = build_corpus(args.root.resolve(), output.resolve(), strict=args.strict)
    print(
        f"MCP corpus: {meta['issueCount']} issues, {meta['pageCount']} pages, "
        f"{meta['termCount']} terms, {len(meta['shards'])} shards"
    )
    if meta["missingTextIssues"] or meta["missingReadingIssues"] or meta["unmappedIssues"]:
        print(
            "Coverage gaps: "
            f"text={meta['missingTextIssues']}; "
            f"reading={meta['missingReadingIssues']}; "
            f"unmapped={meta['unmappedIssues']}"
        )


if __name__ == "__main__":
    main()
,
        "indexed English page text",
    )


def load_reading(path: Path):
    return load_assigned_json(
        path, r"window\.CINEFEX_READING\s*=\s*(\{.*\})\s*;\s*$", "reading metadata"
    )


def normalize_tokens(text: str):
    folded = "".join(
        char for char in unicodedata.normalize("NFKD", text.lower())
        if not unicodedata.combining(char)
    )
    return [
        word for word in re.findall(r"[a-z0-9]+", folded)
        if len(word) > 1 and word not in STOP
    ]


def article_page_map(reading: dict, pages: list):
    mapped = {}
    articles = []
    for article in reading.get("articles", []):
        indices = article.get("indices")
        if not isinstance(indices, list):
            refs = {str(ref) for ref in article.get("refs", [])}
            indices = [i for i, row in enumerate(pages) if str(row[0]) in refs]
        article_id = str(article.get("id", ""))
        if not article_id:
            raise ValueError(f"Issue {reading.get('issue')}: article without stable id")
        entry = {
            "id": article_id,
            "title": str(article.get("title", "")),
            "author": str(article.get("author", "")),
            "pageRefs": [],
        }
        articles.append(entry)
        for index in indices:
            if not isinstance(index, int) or index < 0 or index >= len(pages):
                raise ValueError(
                    f"Issue {reading.get('issue')}: invalid page index {index!r}"
                )
            if index in mapped and mapped[index] != entry:
                raise ValueError(
                    f"Issue {reading.get('issue')}: page index {index} maps to multiple articles"
                )
            mapped[index] = entry
    return mapped, articles


def build_corpus(root: Path, output: Path, strict: bool = False):
    catalog = load_catalog(root)
    catalog_by_issue = {int(row["issue"]): row for row in catalog}
    missing_text, missing_reading, unmapped = [], [], []
    issue_records = {}
    postings = defaultdict(set)
    total_pages = 0
    total_terms = set()

    for issue in sorted(catalog_by_issue):
        text_path = root / "assets/data/search/text" / f"{issue}.js"
        reading_path = root / "issues" / str(issue) / "reading.js"
        if not text_path.is_file():
            missing_text.append(issue)
            continue
        if not reading_path.is_file():
            missing_reading.append(issue)
            continue

        text_data = load_issue_text(text_path)
        reading = load_reading(reading_path)
        if int(reading.get("issue", -1)) != issue:
            raise ValueError(f"Issue {issue}: reading.js issue number mismatch")
        rows = text_data.get("pages", [])
        page_map, articles = article_page_map(reading, rows)
        issue_pages = []
        year_match = re.search(r"\b(19|20)\d{2}\b", str(catalog_by_issue[issue].get("date", "")))
        year = int(year_match.group(0)) if year_match else None

        for index, row in enumerate(rows):
            if index not in page_map:
                continue
            if not isinstance(row, list) or len(row) < 3:
                raise ValueError(f"Issue {issue}: malformed page row at index {index}")
            ref, label, page_text = str(row[0]), str(row[1]), str(row[2]).strip()
            if not page_text:
                continue
            article = page_map[index]
            page_id = issue * 1000 + index
            page = {
                "id": page_id,
                "issue": issue,
                "year": year,
                "index": index,
                "ref": ref,
                "page": ref,
                "label": label,
                "articleId": article["id"],
                "articleTitle": article["title"],
                "author": article["author"],
                "text": page_text,
                "readerUrl": f"{REPO_URL}/issues/{issue}/index.html?reading=text#page={quote(ref, safe='')}",
            }
            issue_pages.append(page)
            article["pageRefs"].append(ref)
            for word in set(normalize_tokens(page_text)):
                postings[word].add(page_id)
                total_terms.add(word)
            total_pages += 1

        if not issue_pages:
            unmapped.append(issue)
            continue
        issue_records[issue] = {
            "issue": issue,
            "date": catalog_by_issue[issue].get("date", text_data.get("date", "")),
            "year": year,
            "articles": articles,
            "pages": issue_pages,
        }

    if strict and (missing_text or missing_reading or unmapped):
        raise ValueError(
            "Incomplete corpus inputs: "
            f"missing text={missing_text}, missing reading={missing_reading}, "
            f"without mapped article pages={unmapped}"
        )

    temp_parent = output.parent
    temp_parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="cinefex-mcp-", dir=temp_parent))
    try:
        (temp_dir / "issues").mkdir()
        (temp_dir / "words").mkdir()
        for issue, record in issue_records.items():
            (temp_dir / "issues" / f"{issue}.json").write_text(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        shards = defaultdict(dict)
        for word, page_ids in postings.items():
            shards[word[:2]][word] = sorted(page_ids)
        for shard, words in shards.items():
            (temp_dir / "words" / f"{shard}.json").write_text(
                json.dumps(words, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        meta = {
            "schemaVersion": 1,
            "source": "existing English search index and reading metadata",
            "language": "en",
            "issues": {
                str(issue): {
                    "date": record["date"],
                    "year": record["year"],
                    "pageCount": len(record["pages"]),
                    "articles": [
                        {"id": a["id"], "title": a["title"], "author": a["author"]}
                        for a in record["articles"]
                    ],
                }
                for issue, record in issue_records.items()
            },
            "issueCount": len(issue_records),
            "pageCount": total_pages,
            "termCount": len(total_terms),
            "shards": sorted(shards),
            "missingTextIssues": missing_text,
            "missingReadingIssues": missing_reading,
            "unmappedIssues": unmapped,
            "version": os.environ.get("GITHUB_SHA", "local"),
        }
        (temp_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )

        if output.exists():
            shutil.rmtree(output)
        temp_dir.replace(output)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    output = args.output or (args.root / "build/mcp-corpus")
    meta = build_corpus(args.root.resolve(), output.resolve(), strict=args.strict)
    print(
        f"MCP corpus: {meta['issueCount']} issues, {meta['pageCount']} pages, "
        f"{meta['termCount']} terms, {len(meta['shards'])} shards"
    )
    if meta["missingTextIssues"] or meta["missingReadingIssues"] or meta["unmappedIssues"]:
        print(
            "Coverage gaps: "
            f"text={meta['missingTextIssues']}; "
            f"reading={meta['missingReadingIssues']}; "
            f"unmapped={meta['unmappedIssues']}"
        )


if __name__ == "__main__":
    main()
,
        "indexed English page text",
    )


def load_reading(path: Path):
    return load_assigned_json(
        path, r"window\.CINEFEX_READING\s*=\s*(\{.*\})\s*;\s*$", "reading metadata"
    )


def normalize_tokens(text: str):
    folded = "".join(
        char for char in unicodedata.normalize("NFKD", text.lower())
        if not unicodedata.combining(char)
    )
    return [
        word for word in re.findall(r"[a-z0-9]+", folded)
        if len(word) > 1 and word not in STOP
    ]


def article_page_map(reading: dict, pages: list):
    mapped = {}
    articles = []
    for article in reading.get("articles", []):
        indices = article.get("indices")
        if not isinstance(indices, list):
            refs = {str(ref) for ref in article.get("refs", [])}
            indices = [i for i, row in enumerate(pages) if str(row[0]) in refs]
        article_id = str(article.get("id", ""))
        if not article_id:
            raise ValueError(f"Issue {reading.get('issue')}: article without stable id")
        entry = {
            "id": article_id,
            "title": str(article.get("title", "")),
            "author": str(article.get("author", "")),
            "pageRefs": [],
        }
        articles.append(entry)
        for index in indices:
            if not isinstance(index, int) or index < 0 or index >= len(pages):
                raise ValueError(
                    f"Issue {reading.get('issue')}: invalid page index {index!r}"
                )
            if index in mapped and mapped[index] != entry:
                raise ValueError(
                    f"Issue {reading.get('issue')}: page index {index} maps to multiple articles"
                )
            mapped[index] = entry
    return mapped, articles


def build_corpus(root: Path, output: Path, strict: bool = False):
    catalog = load_catalog(root)
    catalog_by_issue = {int(row["issue"]): row for row in catalog}
    missing_text, missing_reading, unmapped = [], [], []
    issue_records = {}
    postings = defaultdict(set)
    total_pages = 0
    total_terms = set()

    for issue in sorted(catalog_by_issue):
        text_path = root / "assets/data/search/text" / f"{issue}.js"
        reading_path = root / "issues" / str(issue) / "reading.js"
        if not text_path.is_file():
            missing_text.append(issue)
            continue
        if not reading_path.is_file():
            missing_reading.append(issue)
            continue

        text_data = load_issue_text(text_path)
        reading = load_reading(reading_path)
        if int(reading.get("issue", -1)) != issue:
            raise ValueError(f"Issue {issue}: reading.js issue number mismatch")
        rows = text_data.get("pages", [])
        page_map, articles = article_page_map(reading, rows)
        issue_pages = []
        year_match = re.search(r"\b(19|20)\d{2}\b", str(catalog_by_issue[issue].get("date", "")))
        year = int(year_match.group(0)) if year_match else None

        for index, row in enumerate(rows):
            if index not in page_map:
                continue
            if not isinstance(row, list) or len(row) < 3:
                raise ValueError(f"Issue {issue}: malformed page row at index {index}")
            ref, label, page_text = str(row[0]), str(row[1]), str(row[2]).strip()
            if not page_text:
                continue
            article = page_map[index]
            page_id = issue * 1000 + index
            page = {
                "id": page_id,
                "issue": issue,
                "year": year,
                "index": index,
                "ref": ref,
                "page": ref,
                "label": label,
                "articleId": article["id"],
                "articleTitle": article["title"],
                "author": article["author"],
                "text": page_text,
                "readerUrl": f"{REPO_URL}/issues/{issue}/index.html?reading=text#page={quote(ref, safe='')}",
            }
            issue_pages.append(page)
            article["pageRefs"].append(ref)
            for word in set(normalize_tokens(page_text)):
                postings[word].add(page_id)
                total_terms.add(word)
            total_pages += 1

        if not issue_pages:
            unmapped.append(issue)
            continue
        issue_records[issue] = {
            "issue": issue,
            "date": catalog_by_issue[issue].get("date", text_data.get("date", "")),
            "year": year,
            "articles": articles,
            "pages": issue_pages,
        }

    if strict and (missing_text or missing_reading or unmapped):
        raise ValueError(
            "Incomplete corpus inputs: "
            f"missing text={missing_text}, missing reading={missing_reading}, "
            f"without mapped article pages={unmapped}"
        )

    temp_parent = output.parent
    temp_parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="cinefex-mcp-", dir=temp_parent))
    try:
        (temp_dir / "issues").mkdir()
        (temp_dir / "words").mkdir()
        for issue, record in issue_records.items():
            (temp_dir / "issues" / f"{issue}.json").write_text(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        shards = defaultdict(dict)
        for word, page_ids in postings.items():
            shards[word[:2]][word] = sorted(page_ids)
        for shard, words in shards.items():
            (temp_dir / "words" / f"{shard}.json").write_text(
                json.dumps(words, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        meta = {
            "schemaVersion": 1,
            "source": "existing English search index and reading metadata",
            "language": "en",
            "issues": {
                str(issue): {
                    "date": record["date"],
                    "year": record["year"],
                    "pageCount": len(record["pages"]),
                    "articles": [
                        {"id": a["id"], "title": a["title"], "author": a["author"]}
                        for a in record["articles"]
                    ],
                }
                for issue, record in issue_records.items()
            },
            "issueCount": len(issue_records),
            "pageCount": total_pages,
            "termCount": len(total_terms),
            "shards": sorted(shards),
            "missingTextIssues": missing_text,
            "missingReadingIssues": missing_reading,
            "unmappedIssues": unmapped,
            "version": os.environ.get("GITHUB_SHA", "local"),
        }
        (temp_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )

        if output.exists():
            shutil.rmtree(output)
        temp_dir.replace(output)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    output = args.output or (args.root / "build/mcp-corpus")
    meta = build_corpus(args.root.resolve(), output.resolve(), strict=args.strict)
    print(
        f"MCP corpus: {meta['issueCount']} issues, {meta['pageCount']} pages, "
        f"{meta['termCount']} terms, {len(meta['shards'])} shards"
    )
    if meta["missingTextIssues"] or meta["missingReadingIssues"] or meta["unmappedIssues"]:
        print(
            "Coverage gaps: "
            f"text={meta['missingTextIssues']}; "
            f"reading={meta['missingReadingIssues']}; "
            f"unmapped={meta['unmappedIssues']}"
        )


if __name__ == "__main__":
    main()
,
        "indexed English page text",
    )


def load_reading(path: Path):
    return load_assigned_json(
        path, r"window\.CINEFEX_READING\s*=\s*(\{.*\})\s*;\s*$", "reading metadata"
    )


def normalize_tokens(text: str):
    folded = "".join(
        char for char in unicodedata.normalize("NFKD", text.lower())
        if not unicodedata.combining(char)
    )
    return [
        word for word in re.findall(r"[a-z0-9]+", folded)
        if len(word) > 1 and word not in STOP
    ]


def article_page_map(reading: dict, pages: list):
    mapped = {}
    articles = []
    for article in reading.get("articles", []):
        indices = article.get("indices")
        if not isinstance(indices, list):
            refs = {str(ref) for ref in article.get("refs", [])}
            indices = [i for i, row in enumerate(pages) if str(row[0]) in refs]
        article_id = str(article.get("id", ""))
        if not article_id:
            raise ValueError(f"Issue {reading.get('issue')}: article without stable id")
        entry = {
            "id": article_id,
            "title": str(article.get("title", "")),
            "author": str(article.get("author", "")),
            "pageRefs": [],
        }
        articles.append(entry)
        for index in indices:
            if not isinstance(index, int) or index < 0 or index >= len(pages):
                raise ValueError(
                    f"Issue {reading.get('issue')}: invalid page index {index!r}"
                )
            if index in mapped and mapped[index] != entry:
                raise ValueError(
                    f"Issue {reading.get('issue')}: page index {index} maps to multiple articles"
                )
            mapped[index] = entry
    return mapped, articles


def build_corpus(root: Path, output: Path, strict: bool = False):
    catalog = load_catalog(root)
    catalog_by_issue = {int(row["issue"]): row for row in catalog}
    missing_text, missing_reading, unmapped = [], [], []
    issue_records = {}
    postings = defaultdict(set)
    total_pages = 0
    total_terms = set()

    for issue in sorted(catalog_by_issue):
        text_path = root / "assets/data/search/text" / f"{issue}.js"
        reading_path = root / "issues" / str(issue) / "reading.js"
        if not text_path.is_file():
            missing_text.append(issue)
            continue
        if not reading_path.is_file():
            missing_reading.append(issue)
            continue

        text_data = load_issue_text(text_path)
        reading = load_reading(reading_path)
        if int(reading.get("issue", -1)) != issue:
            raise ValueError(f"Issue {issue}: reading.js issue number mismatch")
        rows = text_data.get("pages", [])
        page_map, articles = article_page_map(reading, rows)
        issue_pages = []
        year_match = re.search(r"\b(19|20)\d{2}\b", str(catalog_by_issue[issue].get("date", "")))
        year = int(year_match.group(0)) if year_match else None

        for index, row in enumerate(rows):
            if index not in page_map:
                continue
            if not isinstance(row, list) or len(row) < 3:
                raise ValueError(f"Issue {issue}: malformed page row at index {index}")
            ref, label, page_text = str(row[0]), str(row[1]), str(row[2]).strip()
            if not page_text:
                continue
            article = page_map[index]
            page_id = issue * 1000 + index
            page = {
                "id": page_id,
                "issue": issue,
                "year": year,
                "index": index,
                "ref": ref,
                "page": ref,
                "label": label,
                "articleId": article["id"],
                "articleTitle": article["title"],
                "author": article["author"],
                "text": page_text,
                "readerUrl": f"{REPO_URL}/issues/{issue}/index.html?reading=text#page={quote(ref, safe='')}",
            }
            issue_pages.append(page)
            article["pageRefs"].append(ref)
            for word in set(normalize_tokens(page_text)):
                postings[word].add(page_id)
                total_terms.add(word)
            total_pages += 1

        if not issue_pages:
            unmapped.append(issue)
            continue
        issue_records[issue] = {
            "issue": issue,
            "date": catalog_by_issue[issue].get("date", text_data.get("date", "")),
            "year": year,
            "articles": articles,
            "pages": issue_pages,
        }

    if strict and (missing_text or missing_reading or unmapped):
        raise ValueError(
            "Incomplete corpus inputs: "
            f"missing text={missing_text}, missing reading={missing_reading}, "
            f"without mapped article pages={unmapped}"
        )

    temp_parent = output.parent
    temp_parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="cinefex-mcp-", dir=temp_parent))
    try:
        (temp_dir / "issues").mkdir()
        (temp_dir / "words").mkdir()
        for issue, record in issue_records.items():
            (temp_dir / "issues" / f"{issue}.json").write_text(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        shards = defaultdict(dict)
        for word, page_ids in postings.items():
            shards[word[:2]][word] = sorted(page_ids)
        for shard, words in shards.items():
            (temp_dir / "words" / f"{shard}.json").write_text(
                json.dumps(words, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        meta = {
            "schemaVersion": 1,
            "source": "existing English search index and reading metadata",
            "language": "en",
            "issues": {
                str(issue): {
                    "date": record["date"],
                    "year": record["year"],
                    "pageCount": len(record["pages"]),
                    "articles": [
                        {"id": a["id"], "title": a["title"], "author": a["author"]}
                        for a in record["articles"]
                    ],
                }
                for issue, record in issue_records.items()
            },
            "issueCount": len(issue_records),
            "pageCount": total_pages,
            "termCount": len(total_terms),
            "shards": sorted(shards),
            "missingTextIssues": missing_text,
            "missingReadingIssues": missing_reading,
            "unmappedIssues": unmapped,
            "version": os.environ.get("GITHUB_SHA", "local"),
        }
        (temp_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )

        if output.exists():
            shutil.rmtree(output)
        temp_dir.replace(output)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    output = args.output or (args.root / "build/mcp-corpus")
    meta = build_corpus(args.root.resolve(), output.resolve(), strict=args.strict)
    print(
        f"MCP corpus: {meta['issueCount']} issues, {meta['pageCount']} pages, "
        f"{meta['termCount']} terms, {len(meta['shards'])} shards"
    )
    if meta["missingTextIssues"] or meta["missingReadingIssues"] or meta["unmappedIssues"]:
        print(
            "Coverage gaps: "
            f"text={meta['missingTextIssues']}; "
            f"reading={meta['missingReadingIssues']}; "
            f"unmapped={meta['unmappedIssues']}"
        )


if __name__ == "__main__":
    main()
