#!/usr/bin/env python3
"""Fail-closed, read-only dry-run planner for the Cinefex translation agent.

This first stage deliberately has no model client and cannot write translations,
checkpoints, manifests, changelogs, or commits.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zlib
from pathlib import Path
from urllib.parse import unquote,urlparse
from page_refs import canonical_page_ref,page_from_filename,page_sort_key

ROOT = Path(__file__).resolve().parents[1]
FIRST_ISSUE = 3
RETRO_REVIEW_ISSUES = (1, 2)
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


def page_record_ids(root:Path,issue:int)->list[str]:
    """Read only filenames; retro-review must not inspect unapproved legacy record bodies."""
    directory=root/"content/it/issues"/str(issue)/"pages"
    if not directory.exists():
        return []
    if not directory.is_dir():
        raise ValueError(f"{directory}: expected directory")
    return sorted((page_from_filename(path.stem) for path in directory.glob("*.json") if path.is_file()),key=page_sort_key)


def page_records(root: Path, issue: int) -> list[str]:
    directory = root / "content/it/issues" / str(issue) / "pages"
    if not directory.exists():
        return []
    if not directory.is_dir():
        raise ValueError(f"{directory}: expected directory")
    pages = []
    for path in sorted(directory.glob("*.json")):
        filename_page=page_from_filename(path.stem)
        record=load_json(path)
        if not isinstance(record,dict):
            raise ValueError(f"{path}: record must be an object")
        page=canonical_page_ref(record.get("page",""))
        if str(record.get("issue",""))!=str(issue):
            raise ValueError(f"{path}: issue identity mismatch")
        if page!=filename_page:
            raise ValueError(f"{path}: page identity mismatch")
        pages.append(page)
    if len(pages)!=len(set(pages)):
        raise ValueError(f"Issue {issue}: duplicate page records")
    return sorted(pages,key=page_sort_key)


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
        filename = Path(unquote(urlparse(source).path)).name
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



def pending_pages(entry: dict) -> dict[str, int]:
    """Pages set aside after too many failed attempts (page → attempts), while the rest of the issue is complete."""
    value = entry.get("pending_pages", {}) if isinstance(entry, dict) else {}
    if not isinstance(value, dict) or any(not isinstance(n, int) or isinstance(n, bool) or n < 1 for n in value.values()):
        raise ValueError("pending_pages must be an object of page and attempts")
    return {canonical_page_ref(page): attempts for page, attempts in value.items()}


def set_aside(entry: dict) -> int:
    """Attempts already made on what was set aside in an issue, pages or titles; 0 when nothing is."""
    titles = entry.get("pending_titles", 0) if isinstance(entry, dict) else 0
    if not isinstance(titles, int) or isinstance(titles, bool) or titles < 0:
        raise ValueError("pending_titles must be a number of attempts")
    return max([titles, *pending_pages(entry).values()])


# What was set aside is tried again after the sequence; from here on it no longer keeps the retro-review waiting.
RETRO_REVIEW_AFTER_ATTEMPTS = 10


def select_next_issue(manifest: dict) -> int | None:
    """Translate issues 3–172 in order, then the pages set aside, then retro-review already completed issues 1–2."""
    issues = manifest.get("issues")
    if not isinstance(issues, dict):
        raise ValueError("Translation manifest issues must be an object")
    missing = [str(n) for n in range(1, TOTAL_ISSUES + 1) if str(n) not in issues]
    if missing:
        raise ValueError("Translation manifest is missing issue entries: " + ", ".join(missing[:10]))
    candidate = None
    for number in range(FIRST_ISSUE, TOTAL_ISSUES + 1):
        entry = issues[str(number)]
        if not isinstance(entry, dict):
            raise ValueError(f"Issue {number}: manifest entry must be an object")
        status, verified = entry.get("status"), entry.get("verified")
        translation_complete = entry.get("translation_complete", verified is True)
        if status not in ("not_started", "in_progress", "completed"):
            raise ValueError(f"Issue {number}: unsupported manifest status {status!r}")
        if not isinstance(verified, bool) or ((status == "completed") != verified):
            raise ValueError(f"Issue {number}: completed and verified must be set together")
        if not isinstance(translation_complete, bool):
            raise ValueError(f"Issue {number}: translation_complete must be an explicit boolean")
        if verified and not translation_complete:
            raise ValueError(f"Issue {number}: verified issue cannot have incomplete translation")
        if not translation_complete and set_aside(entry):
            continue # Everything else is complete: the user allowed the sequence to go on (RL-13).
        if candidate is None and not translation_complete:
            candidate = number
        elif candidate is not None and translation_complete:
            raise ValueError(
                f"Issue {number} has translation_complete ahead of unfinished issue {candidate}; "
                "strict numeric translation order cannot skip an issue"
            )
    if candidate is not None:
        return candidate
    waiting = sorted((set_aside(issues[str(n)]), n) for n in range(FIRST_ISSUE, TOTAL_ISSUES + 1)
                     if not issues[str(n)].get("translation_complete") and set_aside(issues[str(n)]))
    if waiting and waiting[0][0] < RETRO_REVIEW_AFTER_ATTEMPTS:
        return waiting[0][1]
    for number in RETRO_REVIEW_ISSUES:
        entry=issues[str(number)]
        if not isinstance(entry,dict):
            raise ValueError(f"Issue {number}: manifest entry must be an object")
        reviewed=entry.get("editorial_review_complete",False)
        if not isinstance(reviewed,bool):
            raise ValueError(f"Issue {number}: editorial_review_complete must be a boolean")
        if not reviewed:
            return number
    return waiting[0][1] if waiting else None


def indexed_source_files(root: Path, issue: int) -> list[str]:
    """Check only the already reconstructed, explicitly authorized 11..40 sources."""
    text_path = root / "assets/data/search/text" / f"{issue}.js"
    reading_path = root / "issues" / str(issue) / "reading.js"
    for path in (text_path, reading_path):
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Issue {issue}: authorized indexed source is unavailable: {path}")
    text = text_path.read_text(encoding="utf-8")
    if f'CinefexSearchData.register("text/{issue}"' not in text:
        raise ValueError(f"{text_path}: unexpected indexed-text registration")
    reading = load_assignment(reading_path, "CINEFEX_READING")
    articles = reading.get("articles")
    if reading.get("issue") != issue or not isinstance(articles, list):
        raise ValueError(f"{reading_path}: invalid indexed issue/article structure")
    if not any(article.get("format") == "indexed" for article in articles):
        raise ValueError(f"{reading_path}: no authorized indexed article records")
    return [text_path.relative_to(root).as_posix(), reading_path.relative_to(root).as_posix()]

def _registry_status(roadmap: str, code: str) -> str | None:
    registry = roadmap.split("## Registro permanente", 1)[-1]
    match = re.search(rf"^\| {re.escape(code)} \| (ATTIVO|RITIRATO) \|$", registry, re.M)
    return match.group(1) if match else None


def _section_status(roadmap: str, code: str) -> str | None:
    match = re.search(rf"^### {re.escape(code)} ·[^\n]*\n\n\*\*Stato:\*\* ([A-ZÀ-Ü ]+)", roadmap, re.M)
    return match.group(1).strip() if match else None


def validate_roadmap_phase(roadmap: str, candidate_issue: int | None, retry: bool = False) -> str | None:
    """Enforce the roadmap sequence RD-03 → RD-05 → RD-07."""
    if candidate_issue is None:
        return None
    if retry: # A page set aside is tried again when its phase is already closed.
        return "PENDING-PAGES"
    if candidate_issue == 3:
        if _registry_status(roadmap, "RD-03") != "ATTIVO" or _section_status(roadmap, "RD-03") != "IN CORSO":
            raise ValueError("Issue 3 can run only while RD-03 is the active methodology task")
        return "RD-03"
    if candidate_issue in (1, 2):
        if any(_registry_status(roadmap, f"RD-{n}") != "RITIRATO" for n in ("03", "05", "07")):
            raise ValueError("Retro-review of issues 1–2 is allowed only after RD-03, RD-05 and RD-07")
        return "RETRO-REVIEW"
    if _registry_status(roadmap, "RD-03") != "RITIRATO" or "### RD-03 ·" in roadmap:
        raise ValueError("RD-03 must be completed before RD-05 starts")
    if 4 <= candidate_issue <= 10:
        if _registry_status(roadmap, "RD-05") != "ATTIVO" or _section_status(roadmap, "RD-05") != "IN CORSO":
            raise ValueError("Issues 4–10 require RD-05 to be the active roadmap task")
        if _registry_status(roadmap, "RD-07") != "ATTIVO" or _section_status(roadmap, "RD-07") != "DA FARE":
            raise ValueError("RD-07 must remain queued until RD-05 is complete")
        return "RD-05"
    if 11 <= candidate_issue <= 172:
        if _registry_status(roadmap, "RD-05") != "RITIRATO":
            raise ValueError("RD-07 cannot start before RD-05 is completed")
        if _registry_status(roadmap, "RD-07") != "ATTIVO" or _section_status(roadmap, "RD-07") != "IN CORSO":
            raise ValueError("Issues 11–172 require RD-07 to be the active roadmap task")
        return "RD-07"
    raise ValueError(f"Issue {candidate_issue} is outside the active RD-05/RD-07 sequence")


def document_problems(root: Path, candidate_issue: int | None, retry: bool) -> tuple[str | None, list[str]]:
    """Active roadmap task and what is wrong in the documents. The order of the issues depends only on the manifest: a sentence
    changed in a document is a warning and never stops the translation (RL-20)."""
    texts = {name: (root / name).read_text(encoding="utf-8") if (root / name).is_file() else None for name in ("AGENTS.md", "ROADMAP.md", "CHANGELOG.md")}
    problems = [f"Missing required governance file: {name}" for name, text in texts.items() if text is None]
    agents, roadmap, changelog = (texts[name] or "" for name in ("AGENTS.md", "ROADMAP.md", "CHANGELOG.md"))
    if any(rule not in agents for rule in ("RL-08", "RL-09", "RL-10", "RL-12", "RL-13")):
        problems.append("AGENTS.md is missing one or more required translation rules")
    intro = (
        "# CHANGELOG — Registro operativo per agenti\n\n"
        "Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: "
        "decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. "
        "Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive."
    )
    if not changelog.startswith(intro):
        problems.append("CHANGELOG.md permanent heading/introduction mismatch")
    if "senza salti" not in roadmap or "ordine numerico" not in roadmap:
        problems.append("ROADMAP.md does not declare strict sequential translation order")
    active = None
    try:
        active = validate_roadmap_phase(roadmap, candidate_issue, retry)
    except ValueError as exc:
        problems.append(f"ROADMAP.md: {exc}")
    return active, problems


def audit(root: Path) -> dict:
    manifest = load_json(root / "content/it/manifest.json")
    if manifest.get("total_issues") != TOTAL_ISSUES or not isinstance(manifest.get("issues"), dict):
        raise ValueError("Translation manifest does not describe exactly 172 issues")

    candidate_issue = select_next_issue(manifest)
    active_roadmap_rd, document_warnings = document_problems(root, candidate_issue, bool(candidate_issue and set_aside(manifest["issues"][str(candidate_issue)])))
    checkpoint_summary = {}
    source_review_blockers=[]
    for number in range(1, TOTAL_ISSUES + 1):
        entry = manifest["issues"][str(number)]
        if number in RETRO_REVIEW_ISSUES and not isinstance(entry.get("editorial_review_complete",False),bool):
            raise ValueError(f"Issue {number}: editorial_review_complete must be a boolean")
        retro_pending=number in RETRO_REVIEW_ISSUES and not entry.get("editorial_review_complete",False)
        records = page_record_ids(root,number) if number in RETRO_REVIEW_ISSUES else page_records(root, number)
        declared_pages = entry.get("translated_pages", [])
        if not isinstance(declared_pages, list):
            raise ValueError(f"Issue {number}: translated_pages must be an array")
        try:
            declared = [canonical_page_ref(value) for value in declared_pages]
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Issue {number}: invalid translated_pages entry") from exc
        if len(declared) != len(set(declared)):
            raise ValueError(f"Issue {number}: duplicate page IDs in manifest")
        declared.sort(key=page_sort_key)
        if records != declared:
            orphaned=sorted(set(records)-set(declared),key=page_sort_key)
            missing_records=sorted(set(declared)-set(records),key=page_sort_key)
            if retro_pending and orphaned and not missing_records:
                source_review_blockers.append({
                    "issue":number,"orphaned_page_ids":orphaned,
                    "reason":"Existing page record has no declared checkpoint/source mapping; do not inspect its body or use unauthorized sources."
                })
                records=declared
            else:
                raise ValueError(
                    f"Issue {number} checkpoint mismatch: files contain {len(records)} pages, "
                    f"manifest declares {len(declared)}"
                )
        translation_complete = entry.get("translation_complete", entry["verified"])
        if not isinstance(translation_complete, bool):
            raise ValueError(f"Issue {number}: translation_complete must be a boolean")
        if translation_complete and not records:
            raise ValueError(f"Issue {number}: translation_complete issue has no page records")
        if entry["verified"]:
            if not translation_complete or not records:
                raise ValueError(f"Issue {number}: verified issue has incomplete translation records")
        else:
            expected_status = "in_progress" if records else "not_started"
            if entry["status"] != expected_status:
                raise ValueError(
                    f"Issue {number}: status {entry['status']!r} does not match "
                    f"the {expected_status!r} state derived from page records"
                )
        checkpoint_summary[str(number)] = len(records)

    if source_review_blockers and candidate_issue in RETRO_REVIEW_ISSUES:
        return {
            "mode":"dry-run","writes_performed":False,"model_invoked":False,
            "candidate_issue":candidate_issue,"blocked_from_translation":True,"source_coverage_blocked":True,
            "source_review_blockers":source_review_blockers,
            "checkpoint_issues_audited":len(checkpoint_summary),
            "next_step":"Resolve authorized source coverage for the retroactive review; no model request or write is permitted."
        }

    if candidate_issue is None:
        return {
            "mode": "dry-run", "writes_performed": False, "model_invoked": False,
            "candidate_issue": None, "sequence_complete": True,
            "checkpoint_issues_audited": len(checkpoint_summary),
            "blocked_from_translation": True,
            "next_step": "All issues 3..172 are explicitly verified; no further issue is eligible.",
        }

    issue = manifest["issues"][str(candidate_issue)]
    records = page_records(root, candidate_issue)
    if 11 <= candidate_issue <= 40:
        authorized_sources = indexed_source_files(root, candidate_issue)
    else:
        authorized_sources = verify_native_sources(root, candidate_issue)

    catalog = load_assignment(root / "assets/data/catalog.js", "CATALOG")
    catalog_issue = next((item for item in catalog if item.get("issue") == candidate_issue), None)
    if catalog_issue is None:
        raise ValueError(f"Issue {candidate_issue} is missing from the home catalog")

    return {
        "mode": "dry-run", "writes_performed": False, "model_invoked": False,
        "candidate_issue": candidate_issue, "issue_status": issue.get("status"),
        "active_roadmap_rd": active_roadmap_rd,
        "document_warnings": document_warnings,
        "retro_review_blockers":source_review_blockers,"source_coverage_blocked":False,
        "existing_page_count": len(records), "existing_pages": records,
        "authorized_sources_checked": authorized_sources,
        "catalog_titles_present": bool(catalog_issue.get("stories")),
        "checkpoint_issues_audited": len(checkpoint_summary),
        "later_partial_work_is_not_skipped": True,
        "reader_verification_is_non_blocking": True,
        "translation_complete_required_before_next_issue": True,
        "next_step": (
            f"Work only on issue {candidate_issue} within {active_roadmap_rd or 'the translation sequence'}; complete the entire "
            "roadmap phase before advancing to the next RD. "
            "Reader verification may happen later and never blocks progression."
        ),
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
    for problem in report.get("document_warnings", []):
        print(f"::warning::{problem}", file=sys.stderr)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
