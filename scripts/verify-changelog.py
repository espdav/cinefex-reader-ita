#!/usr/bin/env python3
"""Ensure every commit after the documented baseline has exactly one CHANGELOG entry."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = ROOT / "CHANGELOG.md"
BASELINE = "0e6683daa68b91236ea372f0db5515a140de10ac"
PENDING = "## Commit corrente — hash da registrare nel successivo aggiornamento"


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()


def main() -> int:
    text = CHANGELOG.read_text(encoding="utf-8")
    if git("cat-file", "-t", BASELINE) != "commit":
        raise RuntimeError(f"Documented CHANGELOG baseline is unavailable: {BASELINE}")

    commits = git("rev-list", "--reverse", f"{BASELINE}..HEAD").splitlines()
    if not commits:
        raise RuntimeError("No commits found after the documented CHANGELOG baseline")

    pending_count = text.count(PENDING)
    if pending_count != 1:
        raise RuntimeError(
            f"Expected exactly one pending current-commit entry, found {pending_count}"
        )

    missing: list[str] = []
    duplicated: list[str] = []
    # HEAD cannot contain its own SHA in its tree; all its ancestors must be recorded.
    for sha in commits[:-1]:
        count = len(re.findall(rf"(?<![0-9a-f]){re.escape(sha)}(?![0-9a-f])", text))
        if count == 0:
            missing.append(sha)
        elif count > 1:
            duplicated.append(sha)

    pending_pos = text.index(PENDING)
    completed_positions = [text.find(sha) for sha in commits[:-1] if sha in text]
    if completed_positions and pending_pos > min(completed_positions):
        raise RuntimeError("Pending current-commit entry must be above completed entries")

    if missing or duplicated:
        if missing:
            print("CHANGELOG entries missing:", *missing, sep="\n- ", file=sys.stderr)
        if duplicated:
            print("CHANGELOG entries duplicated:", *duplicated, sep="\n- ", file=sys.stderr)
        return 1

    print(
        f"CHANGELOG OK: {len(commits) - 1} completed commit entries; "
        "one pending entry for HEAD."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"CHANGELOG validation error: {error}", file=sys.stderr)
        raise SystemExit(1)
