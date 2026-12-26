#!/usr/bin/env python3
"""Build a separate Italian full-text index from translated page JSON.

Usage: python3 scripts/indexing/build-search-it.py [repo root] [--issue N]

Every run rebuilds the complete index, including partial translations. --issue N
asserts that the issue is represented; it does not create a partial index.
English files supply only page refs/labels, dates, covers and ad metadata.
English page text is never indexed.
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from page_refs import page_filename, page_sort_key

STOP = set("""the a an and or of to in on at by for with from as is was were be been are it its this that these those
he she they his her their we our you your i me my not no but so if then than there here which who whom what when where
how all any each also into over out up down about after before more most such only own same can could would should will
just very had has have do did does one two il lo la i gli le un uno una di del dello della dei degli delle al allo alla ai agli alle da dal dallo dalla dai dagli dalle in nel nello nella nei negli nelle su sul sullo sulla sui sugli sulle con per tra fra che chi cui non si è e o ma come più meno anche questo questa questi queste quello quella quelli quelle sono era essere avere ha hanno ho hai io tu noi voi loro mi ti ci vi ne""".split())
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"


def read_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def read_registered_js(path: Path, expected_key: str):
    """Read the JSON payload of a generated CinefexSearchData.register call."""
    body = path.read_text(encoding="utf-8")
    match = re.search(
        r'CinefexSearchData\.register\(\s*"' + re.escape(expected_key) +
        r'"\s*,\s*(\{.*\})\s*\);?\s*$', body, re.S
    )
    if not match:
        raise ValueError(f"Invalid registered search data: {path}")
    return json.loads(match.group(1))


def b36(value: int) -> str:
    if value < 0:
        raise ValueError("base36 accepts non-negative values")
    if value == 0:
        return "0"
    out = ""
    while value:
        value, rem = divmod(value, 36)
        out = ALPHABET[rem] + out
    return out


def search_words(value: str):
    folded = "".join(
        c for c in unicodedata.normalize("NFKD", value.lower())
        if not unicodedata.combining(c)
    )
    folded = folded.replace("'", "").replace("’", "")
    return {
        word for word in re.findall(r"[a-z0-9]+", folded)
        if len(word) > 1 and word not in STOP
    }


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def source_page(page_ref: str, source_refs) -> str:
    """The printed page of a translated record: the parts of a divided page (20.2, 11.11) belong to pages 20 and 11."""
    return page_ref if page_ref in source_refs else page_ref.rpartition(".")[0]


def build(root: Path, selected_issue: int | None = None):
    manifest = read_json(root / "content/it/manifest.json")
    english_root = root / "assets/data/search"
    english_meta = read_registered_js(english_root / "meta.js", "meta")
    out = english_root / "it"
    (out / "words").mkdir(parents=True, exist_ok=True)
    (out / "text").mkdir(parents=True, exist_ok=True)

    postings = defaultdict(list)
    issue_meta = {}
    selected = []
    indexed_pages = 0

    for issue_text, entry in sorted(manifest.get("issues", {}).items(), key=lambda item: int(item[0])):
        issue = int(issue_text)
        refs = entry.get("translated_pages", [])
        if not refs:
            continue
        if len(refs) != len(set(map(str, refs))):
            raise ValueError(f"Duplicate translated page IDs in issue {issue}")

        source = read_registered_js(english_root / f"text/{issue}.js", f"text/{issue}")
        source_rows = source.get("pages", [])
        source_by_ref = {str(row[0]): (index, row) for index, row in enumerate(source_rows)}
        if len(source_by_ref) != len(source_rows):
            raise ValueError(f"Duplicate source page refs in issue {issue}")

        rows = []
        row_of = {}
        for page_ref in sorted(map(str, refs), key=page_sort_key):
            printed = source_page(page_ref, source_by_ref)
            if printed not in source_by_ref:
                raise ValueError(f"Issue {issue}: page {page_ref} is absent from source page map")
            page_index, source_row = source_by_ref[printed]
            page_path = root / "content/it/issues" / str(issue) / "pages" / f"{page_filename(page_ref)}.json"
            if not page_path.is_file():
                raise FileNotFoundError(f"Missing translated page JSON: {page_path}")
            translated = read_json(page_path)
            if str(translated.get("issue")) != str(issue) or str(translated.get("page")) != page_ref:
                raise ValueError(f"Issue/page identity mismatch in {page_path}")
            heading = translated.get("heading", "")
            byline = translated.get("byline", "")
            body = translated.get("translation", "")
            if not isinstance(heading, str) or not isinstance(byline, str) or not isinstance(body, str):
                raise ValueError(f"Invalid heading, byline or translation in {page_path}")
            captions = translated.get("captions", [])
            if not isinstance(captions, list) or any(not isinstance(caption, str) for caption in captions):
                raise ValueError(f"Invalid captions in {page_path}")
            searchable = " ".join([
                heading, byline, body,
                *[caption for caption in captions if caption.strip()],
            ]).strip()
            if not searchable:
                continue  # A page of images only: nothing to find, and no reason to stop the publication of the site.
            if printed in row_of:
                row_of[printed][3] += " " + searchable
            else:
                row_of[printed] = [page_index, printed, heading or source_row[1], searchable]
                rows.append(row_of[printed])
            key = issue * 1000 + page_index
            for word in sorted(search_words(searchable)):
                postings[word].append(key)  # Repeated keys of divided pages are removed below.
            indexed_pages += 1

        issue_data = english_meta.get("issues", {}).get(str(issue))
        if not issue_data:
            raise ValueError(f"Missing English issue metadata for issue {issue}")
        issue_meta[str(issue)] = {
            "date": source.get("date") or issue_data[0],
            "cover": issue_data[1],
            "ads": issue_data[2],
            "translated_pages": len(rows),
        }
        write_json(out / "text" / f"{issue}.json", {
            "issue": issue,
            "date": issue_meta[str(issue)]["date"],
            "pages": rows,
        })
        selected.append(issue)

    if selected_issue is not None and selected_issue not in selected:
        raise ValueError(f"Issue {selected_issue} has no translated pages in the manifest")

    for path in (out / "text").glob("*.json"):
        if path.stem not in issue_meta:
            path.unlink()

    shards = defaultdict(dict)
    for word, keys in sorted(postings.items()):
        previous = 0
        encoded = []
        for key in sorted(set(keys)):
            encoded.append(b36(key - previous))
            previous = key
        shards[word[:2]][word] = ",".join(encoded)

    for shard, table in sorted(shards.items()):
        write_json(out / "words" / f"{shard}.json", table)
    for path in (out / "words").glob("*.json"):
        if path.stem not in shards:
            path.unlink()

    write_json(out / "meta.json", {
        "version": 1,
        "locale": manifest.get("locale", "it-IT"),
        "issues": issue_meta,
        "shards": sorted(shards),
        "issue_count": len(selected),
        "page_count": indexed_pages,
        "word_count": len(postings),
    })
    size = sum(path.stat().st_size for path in out.rglob("*.json"))
    print(f"Italian search index: {len(selected)} issues, {indexed_pages} pages, "
          f"{len(postings)} words in {len(shards)} shards, {size / 1e6:.2f} MB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=None)
    parser.add_argument("--issue", type=int, help="assert that this issue is included in the complete rebuild")
    args = parser.parse_args()
    root = args.root.resolve() if args.root else Path(__file__).resolve().parents[2]
    build(root, args.issue)


if __name__ == "__main__":
    main()
