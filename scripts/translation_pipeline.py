#!/usr/bin/env python3
"""Fail-closed preparation of one issue's authorized translation work units."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from translation_agent import audit, load_assignment
from translation_prompt import build_translation_prompt, build_story_titles_prompt
from translation_source import extract_issue_native_sources


def prepare_issue(root: Path) -> dict:
    report = audit(root)
    issue = report.get("candidate_issue")
    if issue is None:
        return {"mode": "prepare-dry-run", "candidate_issue": None,
                "pending_pages": 0, "model_invoked": False, "writes_performed": False}
    if 11 <= issue <= 40:
        raise ValueError(
            f"Issue {issue}: indexed-source extraction requires its dedicated structured adapter; "
            "no generic or OCR fallback is permitted"
        )

    existing_dir = root / "content/it/issues" / str(issue) / "pages"
    existing = {
        str(int(path.stem))
        for path in existing_dir.glob("*.json")
        if path.is_file() and path.stem.isdigit()
    } if existing_dir.exists() else set()

    articles = extract_issue_native_sources(root, issue)
    reading = load_assignment(root / "issues" / str(issue) / "reading.js", "CINEFEX_READING")
    article_metadata = {str(item.get("id")): item for item in reading["articles"]}
    pending_by_article = {}
    seen = set()
    for article in articles:
        article_id = article["article_id"]
        metadata = article_metadata.get(article_id)
        if metadata is None:
            raise ValueError(f"Issue {issue}: missing metadata for article {article_id}")
        pending = []
        for page in article["pages"]:
            page_id = str(page["page"])
            if page_id in seen:
                raise ValueError(f"Issue {issue}: duplicate source page {page_id} across articles")
            seen.add(page_id)
            if page_id not in existing:
                pending.append(page)
        if pending:
            pending_by_article[article_id] = {
                "article": {
                    "id": article_id,
                    "title": str(metadata.get("title", "")),
                    "author": str(metadata.get("author", "")),
                },
                "source_file": article["source_file"],
                "pages": pending,
            }

    all_source_pages = len(seen)
    if not pending_by_article:
        raise ValueError(
            f"Issue {issue}: no missing source pages remain but translation_complete is false; "
            "manual reconciliation is required"
        )

    issue_data = load_assignment(root / "issues" / str(issue) / "data.js", "ISSUE")
    catalog = load_assignment(root / "assets/data/catalog.js", "CATALOG")
    if issue_data.get("issue") != issue or not isinstance(issue_data.get("stories"), list):
        raise ValueError(f"Issue {issue}: invalid sidebar story metadata")
    matches = [item for item in catalog if isinstance(item, dict) and item.get("issue") == issue]
    if len(matches) != 1 or matches[0].get("stories") != [s.get("title") for s in issue_data["stories"]]:
        raise ValueError(f"Issue {issue}: home/sidebar story metadata mismatch")
    stories = issue_data["stories"]
    title_prompt = build_story_titles_prompt(issue, stories)

    work_units = []
    for article_id, item in pending_by_article.items():
        prompt = build_translation_prompt(issue, item["article"], item["pages"])
        work_units.append({
            "article_id": article_id,
            "page_count": len(item["pages"]),
            "pages": [page["page"] for page in item["pages"]],
            "source_file": item["source_file"],
            "prompt_characters": len(prompt),
        })

    return {
        "mode": "prepare-dry-run",
        "candidate_issue": issue,
        "article_count": len(articles),
        "source_page_count": all_source_pages,
        "existing_page_count": len(existing),
        "pending_page_count": sum(item["page_count"] for item in work_units),
        "pending_pages": [page for item in work_units for page in item["pages"]],
        "work_units": work_units,
        "story_title_count": len(stories),
        "story_title_prompt_characters": len(title_prompt),
        "model_invoked": False,
        "writes_performed": False,
        "next_step": "Prompts are structurally ready; AI invocation remains disabled until the zero-cost Copilot gate is proven.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", required=True,
                        help="required: prepare only; no model calls or writes")
    parser.parse_args()
    try:
        result = prepare_issue(Path(__file__).resolve().parents[1])
    except (OSError, ValueError) as exc:
        print(json.dumps({"mode": "prepare-dry-run", "blocked": True, "error": str(exc)},
                         ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
