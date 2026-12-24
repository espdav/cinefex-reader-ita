#!/usr/bin/env python3
"""Read-only issue preparation stage for the cloud translation agent.

Combines the fail-closed planner with authorized source extraction and existing
page checkpoints. It never invokes an AI model or writes repository files.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from translation_agent import audit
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
    pending = []
    seen = set()
    for article in articles:
        for page in article["pages"]:
            page_id = str(page["page"])
            if page_id in seen:
                raise ValueError(f"Issue {issue}: duplicate source page {page_id} across articles")
            seen.add(page_id)
            if page_id not in existing:
                pending.append({
                    "article_id": article["article_id"],
                    "source_file": article["source_file"],
                    "page": page,
                })

    if not pending:
        raise ValueError(
            f"Issue {issue}: no missing source pages remain but translation_complete is false; "
            "manual reconciliation is required"
        )

    return {
        "mode": "prepare-dry-run",
        "candidate_issue": issue,
        "article_count": len(articles),
        "source_page_count": len(seen),
        "existing_page_count": len(existing),
        "pending_page_count": len(pending),
        "pending_pages": [
            {"article_id": item["article_id"], "page": item["page"]["page"]}
            for item in pending
        ],
        "model_invoked": False,
        "writes_performed": False,
        "next_step": "Only pending pages may be sent to the constrained translator after the free-usage gate is verified.",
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
