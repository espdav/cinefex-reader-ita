#!/usr/bin/env python3
"""Synchronize Italian translation status from the page records on disk.

The manifest remains the published status source. Page coverage and in-progress
state are derived from actual JSON records. Translation production completion
is tracked separately from the later human Reader verification.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
from page_refs import canonical_page_ref,page_from_filename,page_sort_key


def page_records(content_root: Path, issue: str) -> list[str]:
    directory = content_root / "issues" / issue / "pages"
    if not directory.exists():
        return []
    if not directory.is_dir():
        raise ValueError(f"{directory} exists but is not a directory")

    pages: list[str] = []
    for path in sorted(directory.glob("*.json")):
        filename_page=page_from_filename(path.stem)
        try:
            record=json.loads(path.read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError) as exc:
            raise ValueError(f"Invalid page record {path}: {exc}") from exc
        if not isinstance(record,dict):
            raise ValueError(f"Page record must be an object: {path}")
        page=canonical_page_ref(record.get("page",""))
        if page!=filename_page:
            raise ValueError(f"Page identity mismatch in {path}: page={page!r}")
        record_issue=record.get("issue")
        if str(record_issue)!=issue:
            raise ValueError(f"Issue identity mismatch in {path}: issue={record_issue!r}")
        pages.append(page)
    if len(pages)!=len(set(pages)):
        raise ValueError(f"Duplicate page IDs for issue {issue}")
    return sorted(pages,key=page_sort_key)


def active_issue(issues: dict[str, Any]) -> str | None:
    """The issue the agent is working on: the first of the sequence 3..172 not completely translated.

    Its pages are published only when the whole issue is ready, so they cannot tell that the work has begun.
    """
    pending = [int(issue) for issue, entry in issues.items()
               if int(issue) >= 3 and isinstance(entry, dict) and entry.get("translation_complete") is not True]
    return str(min(pending)) if pending else None


def synchronize(manifest: dict[str, Any], content_root: Path) -> bool:
    issues = manifest.get("issues")
    if not isinstance(issues, dict):
        raise ValueError("Manifest must contain an issues object")

    known = set(issues)
    issues_root = content_root / "issues"
    if issues_root.exists():
        for directory in issues_root.iterdir():
            if directory.is_dir() and directory.name.isdigit() and directory.name not in known:
                raise ValueError(f"Issue directory missing from manifest: {directory}")

    changed = False
    completed = 0
    active = active_issue(issues)
    for issue, entry in issues.items():
        if not isinstance(entry, dict):
            raise ValueError(f"Manifest entry for issue {issue} must be an object")

        pages = page_records(content_root, issue)
        old_pages = entry.get("translated_pages", [])
        if old_pages != pages:
            entry["translated_pages"] = pages
            changed = True

        translation_complete = entry.get("translation_complete", False)
        if not isinstance(translation_complete, bool):
            raise ValueError(f"Issue {issue}: translation_complete must be a boolean")
        if entry.get("verified") is True:
            if not pages:
                raise ValueError(f"Issue {issue} is verified but has no page records")
            if not translation_complete:
                entry["translation_complete"] = True
                translation_complete = True
                changed = True
            completed += 1
            continue
        if translation_complete and not pages:
            raise ValueError(f"Issue {issue} is translation_complete but has no page records")
        if "translation_complete" not in entry:
            entry["translation_complete"] = False
            changed = True

        new_status = "in_progress" if pages or issue == active else "not_started"
        if entry.get("status") != new_status:
            entry["status"] = new_status
            changed = True
        if entry.get("verified") is not False:
            entry["verified"] = False
            changed = True

    if manifest.get("completed_issues") != completed:
        manifest["completed_issues"] = completed
        changed = True
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="repository root (defaults to the script's parent repository)")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="write the synchronized manifest")
    mode.add_argument("--check", action="store_true", help="fail if the manifest is out of sync")
    args = parser.parse_args()

    manifest_path = args.root / "content" / "it" / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        changed = synchronize(manifest, args.root / "content" / "it")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Translation status sync failed: {exc}", file=sys.stderr)
        return 1

    if args.check:
        if changed:
            print("Translation manifest is out of sync; run: python scripts/sync_translation_status.py --write",
                  file=sys.stderr)
            return 1
        print("Translation manifest is synchronized.")
        return 0

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(f"Synchronized {len(manifest['issues'])} issue statuses in {manifest_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
