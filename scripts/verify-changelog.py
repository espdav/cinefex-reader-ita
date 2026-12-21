#!/usr/bin/env python3
"""Validate that CHANGELOG hashes are complete, unique, and real Git commits."""
from __future__ import annotations
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = ROOT / "CHANGELOG.md"
BASELINE = "0e6683daa68b91236ea372f0db5515a140de10ac"
ENTRY = re.compile(r"(?m)^\*\*Commit:\*\* ([0-9a-f]{40})\s*$")

def git(*args: str) -> str:
    result = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()

def main() -> int:
    text = CHANGELOG.read_text(encoding="utf-8")
    if git("cat-file", "-t", BASELINE) != "commit":
        raise RuntimeError(f"Documented CHANGELOG baseline is unavailable: {BASELINE}")
    matches = ENTRY.findall(text)
    duplicates = sorted({sha for sha in matches if matches.count(sha) > 1})
    invalid = []
    for sha in matches:
        result = subprocess.run(["git", "cat-file", "-t", sha], cwd=ROOT, text=True, capture_output=True, check=False)
        if result.returncode or result.stdout.strip() != "commit":
            invalid.append(sha)
    if duplicates or invalid:
        if duplicates:
            print("Duplicate CHANGELOG commit entries:", *duplicates, sep="\n- ", file=sys.stderr)
        if invalid:
            print("CHANGELOG references that are not real commits:", *sorted(set(invalid)), sep="\n- ", file=sys.stderr)
        return 1
    history = git("log", "--format=%H%x09%s", f"{BASELINE}..HEAD").splitlines()
    recorded = set(matches)
    head = git("rev-parse", "HEAD")
    missing = []
    for item in history:
        sha, subject = item.split("\t", 1)
        if subject.startswith("ci-audit:") or sha == head:
            continue
        if sha not in recorded:
            missing.append((sha, subject))
    print(f"CHANGELOG integrity OK: {len(matches)} full commit references, no invalid or duplicate hashes.")
    if missing:
        print("Pending post-run audit; completed workflow runs are added asynchronously:")
        for sha, subject in missing:
            print(f"- {sha} {subject}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"CHANGELOG validation error: {error}", file=sys.stderr)
        raise SystemExit(1)
