#!/usr/bin/env python3
"""Fail-closed, read-only dry-run planner for the Cinefex translation agent.

This first stage deliberately has no model client and cannot write translations,
checkpoints, manifests, changelogs, or commits.
"""
from __future__ import annotations

import argparse
import json
import zlib
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
FIRST_ISSUE = 3
TOTAL_ISSUES = 172


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def load_assignment(path: Path, variable: str):
    source = path.read_text(encoding="utf-8")
    marker = f"window.{variable}="
    if marker not in source:
        raise ValueError(f"{path}: missing {marker}")
    raw = source.split(marker, 1)[1].strip()
    if raw.endswith(";"):
        raw = raw[:-1]
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid {variable} JSON: {exc}") from exc


def page_records(root: Path, issue: int) -> list[str]:
    directory = root / "content/it/issues" / str(issue) / "pages"
    if not directory.exists():
        return []
    if not directory.is_dir():
        raise ValueError(f"{directory}: expected directory")
    pages = []
    for path in sorted(directory.glob("*.json")):
        if not path.stem.isdigit():
            raise ValueError(f"{path}: page filename must be numeric")
        record = load_json(path)
        if not isinstance(record, dict):
            raise ValueError(f"{path}: record must be an object")
        page = str(record.get("page", ""))
        if str(record.get("issue", "")) != str(issue):
            raise ValueError(f"{path}: issue identity mismatch")
        if not page.isdigit() or str(int(page)) != str(int(path.stem)):
            raise ValueError(f"{path}: page identity mismatch")
        pages.append(str(int(page)))
    if len(pages) != len(set(pages)):
        raise ValueError(f"Issue {issue}: duplicate page records")
    return sorted(pages, key=int)


def verify_native_sources(root: Path, issue: int) -> list[str]:
    reading_path = root / "issues" / str(issue) / "reading.js"
    reading = load_assignment(reading_path, "CINEFEX_READING")
    if reading.get("issue") != issue or not isinstance(reading.get("articles"), list):
        raise ValueError(f"{reading_path}: invalid issue/article structure")
    verified = []
    for article in reading["articles"]:
        source = article.get("source")
        if not source:
            continue
        filename = Path(urlparse(source).path).name
        if not filename or not isinstance(article.get("sourceBytes"), int) or not isinstance(article.get("sourceCrc"), int):
            raise ValueError(f"Issue {issue} article {article.get('id')}: incomplete source integrity metadata")
        asset = root / "issues" / str(issue) / "assets" / filename
        try:
            data = asset.read_bytes()
        except OSError as exc:
            raise ValueError(f"{asset}: native source unavailable: {exc}") from exc
        actual_crc = zlib.crc32(data) & 0xFFFFFFFF
        if len(data) != article["sourceBytes"] or actual_crc != article["sourceCrc"]:
            raise ValueError(
                f"{asset}: integrity mismatch "
                f"(bytes {len(data)}/{article['sourceBytes']}, CRC32 {actual_crc}/{article['sourceCrc']})"
            )
        verified.append(asset.relative_to(root).as_posix())
    if not verified:
        raise ValueError(f"Issue {issue}: no authorized native ReadingView source found")
    return verified


def audit(root: Path) -> dict:
    required = ["AGENTS.md", "ROADMAP.md", "CHANGELOG.md", "content/it/manifest.json"]
    missing = [name for name in required if not (root / name).is_file()]
    if missing:
        raise ValueError("Missing required governance files: " + ", ".join(missing))

    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    roadmap = (root / "ROADMAP.md").read_text(encoding="utf-8")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    if any(rule not in agents for rule in ("RL-08", "RL-09", "RL-10", "RL-12", "RL-13")):
        raise ValueError("AGENTS.md is missing one or more required translation rules")
    if any(code not in roadmap for code in ("RD-14", "RD-03", "RD-05", "RD-07")):
        raise ValueError("ROADMAP.md is missing the required translation sequence")
    intro = (
        "# CHANGELOG — Registro operativo per agenti\n\n"
        "Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: "
        "decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. "
        "Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive."
    )
    if not changelog.startswith(intro):
        raise ValueError("CHANGELOG.md permanent heading/introduction mismatch")

    manifest = load_json(root / "content/it/manifest.json")
    if manifest.get("total_issues") != TOTAL_ISSUES or not isinstance(manifest.get("issues"), dict):
        raise ValueError("Translation manifest does not describe exactly 172 issues")
    if str(FIRST_ISSUE) not in manifest["issues"]:
        raise ValueError("Issue 3 is missing from the translation manifest")

    issue = manifest["issues"][str(FIRST_ISSUE)]
    records = page_records(root, FIRST_ISSUE)
    declared = sorted(issue.get("translated_pages", []), key=lambda value: int(value))
    if records != declared:
        raise ValueError(
            f"Issue 3 checkpoint mismatch: files contain {len(records)} pages, "
            f"manifest declares {len(declared)}"
        )
    if issue.get("verified") is True or issue.get("status") == "completed":
        raise ValueError("Issue 3 is already marked complete; human workflow must resolve this state")

    native_sources = verify_native_sources(root, FIRST_ISSUE)
    catalog = load_assignment(root / "assets/data/catalog.js", "CATALOG")
    catalog_issue = next((item for item in catalog if item.get("issue") == FIRST_ISSUE), None)
    if catalog_issue is None:
        raise ValueError("Issue 3 is missing from the home catalog")

    return {
        "mode": "dry-run",
        "writes_performed": False,
        "model_invoked": False,
        "candidate_issue": FIRST_ISSUE,
        "issue_status": issue.get("status"),
        "existing_page_count": len(records),
        "existing_pages": records,
        "native_sources_verified": native_sources,
        "catalog_titles_present": bool(catalog_issue.get("stories")),
        "next_step": "RD-14 technical gates and RD-03 editorial experiment; no translation is authorized by this dry-run",
        "blocked_from_translation": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", required=True,
                        help="required: audit only; no model or repository writes")
    parser.parse_args()
    try:
        report = audit(ROOT)
    except (ValueError, OSError) as exc:
        print(json.dumps({"mode": "dry-run", "blocked": True, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
