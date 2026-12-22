#!/usr/bin/env python3
"""Audit read-only dell'integrità dei ReadingView locali rispetto a reading.js.

Dalla root del repository:
  python scripts/audit_readingview_integrity.py --start-issue 1 --end-issue 81 \
      --json /tmp/readingview-integrity-1-81.json

Gli issue 11–40 sono sempre esclusi. Nessun file viene modificato.
"""
from __future__ import annotations

import argparse
import json
import sys
import zlib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

EXCLUDED_ISSUES = set(range(11, 41))
HTML_SUFFIX = ".readingview.html"
STATUSES = ("OK", "MISSING", "MISMATCH", "UNEXPECTED", "READING_JS_ERROR")


def parse_reading_js(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    marker = "window.CINEFEX_READING"
    start = raw.find(marker)
    if start < 0:
        raise ValueError("assegnazione window.CINEFEX_READING non trovata")
    equals = raw.find("=", start + len(marker))
    if equals < 0:
        raise ValueError("assegnazione JSON non valida")
    payload = raw[equals + 1:].strip()
    if payload.endswith(";"):
        payload = payload[:-1].rstrip()
    data = json.loads(payload)
    if not isinstance(data, dict) or not isinstance(data.get("articles"), list):
        raise ValueError("struttura reading.js non valida: articles mancante")
    return data


def source_filename(source: str) -> str:
    name = Path(unquote(urlsplit(source).path)).name
    if not name or Path(name).name != name or not name.lower().endswith(".html"):
        raise ValueError(f"source non identifica un file HTML: {source}")
    return name


def result(issue: int, article_id, path: str, status: str, detail: str,
           expected_bytes=None, actual_bytes=None, expected_crc32=None,
           actual_crc32=None) -> dict:
    return {
        "issue": issue, "article_id": article_id, "path": path,
        "status": status, "detail": detail,
        "expected_bytes": expected_bytes, "actual_bytes": actual_bytes,
        "expected_crc32": expected_crc32, "actual_crc32": actual_crc32,
    }


def inspect_issue(root: Path, issue: int) -> list[dict]:
    issue_dir = root / "issues" / str(issue)
    reading_path = issue_dir / "reading.js"
    asset_dir = issue_dir / "assets"
    if not reading_path.is_file():
        return [result(issue, None, str(reading_path.relative_to(root)),
                       "READING_JS_ERROR", "reading.js mancante")]
    try:
        reading = parse_reading_js(reading_path)
        if reading.get("issue") != issue:
            raise ValueError(f"issue interno {reading.get('issue')!r} diverso dalla cartella {issue}")
    except Exception as exc:
        return [result(issue, None, str(reading_path.relative_to(root)),
                       "READING_JS_ERROR", str(exc))]

    findings = []
    expected_names = set()
    for article in reading["articles"]:
        if not isinstance(article, dict) or not article.get("source"):
            continue
        try:
            filename = source_filename(article["source"])
        except Exception as exc:
            findings.append(result(issue, article.get("id"), str(reading_path.relative_to(root)),
                                   "READING_JS_ERROR", str(exc)))
            continue
        if not filename.lower().endswith(HTML_SUFFIX):
            continue
        expected_names.add(filename)
        target = asset_dir / filename
        relpath = str(target.relative_to(root))
        size, crc = article.get("sourceBytes"), article.get("sourceCrc")
        if not isinstance(size, int) or size < 0:
            findings.append(result(issue, article.get("id"), relpath, "READING_JS_ERROR",
                                   "sourceBytes assente o non valido", size, None, crc, None))
            continue
        if not isinstance(crc, int) or not 0 <= crc <= 0xFFFFFFFF:
            findings.append(result(issue, article.get("id"), relpath, "READING_JS_ERROR",
                                   "sourceCrc assente o non valido", size, None, crc, None))
            continue
        if not target.is_file():
            findings.append(result(issue, article.get("id"), relpath, "MISSING",
                                   "HTML locale non presente", size, None, crc, None))
            continue
        try:
            data = target.read_bytes()
        except OSError as exc:
            findings.append(result(issue, article.get("id"), relpath, "MISMATCH",
                                   f"lettura file fallita: {exc}", size, None, crc, None))
            continue
        actual_size = len(data)
        actual_crc = zlib.crc32(data) & 0xFFFFFFFF
        ok = actual_size == size and actual_crc == crc
        findings.append(result(issue, article.get("id"), relpath,
                               "OK" if ok else "MISMATCH",
                               "dimensione e CRC32 conformi" if ok else "dimensione e/o CRC32 non conformi",
                               size, actual_size, crc, actual_crc))

    if asset_dir.is_dir():
        for path in sorted(asset_dir.iterdir()):
            if path.is_file() and path.name.lower().endswith(HTML_SUFFIX) and path.name not in expected_names:
                findings.append(result(issue, None, str(path.relative_to(root)), "UNEXPECTED",
                                       "HTML ReadingView non referenziato in reading.js",
                                       None, path.stat().st_size, None, None))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--start-issue", type=int, default=1)
    parser.add_argument("--end-issue", type=int, default=172)
    parser.add_argument("--json", dest="json_path", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.start_issue < 1 or args.end_issue < args.start_issue:
        parser.error("intervallo issue non valido")
    if not (root / "issues").is_dir():
        parser.error(f"cartella issues non trovata sotto {root}")

    checked = [n for n in range(args.start_issue, args.end_issue + 1) if n not in EXCLUDED_ISSUES]
    findings = [item for issue in checked for item in inspect_issue(root, issue)]
    counts = Counter(item["status"] for item in findings)
    print(f"Audit ReadingView: issue {args.start_issue}–{args.end_issue}; esclusi 11–40")
    print(f"Issue esaminati: {len(checked)} | record/file: {len(findings)}")
    for status in STATUSES:
        print(f"{status:18} {counts.get(status, 0)}")
    anomalies = [item for item in findings if item["status"] != "OK"]
    if anomalies:
        print("\nAnomalie:")
        for item in anomalies:
            print(f'{item["status"]:18} issue {item["issue"]:>3} articolo {item["article_id"] or "-":>4} '
                  f'{item["path"]} — {item["detail"]}')
            if item["expected_bytes"] is not None or item["actual_bytes"] is not None:
                print(f'{"":18} byte attesi/effettivi {item["expected_bytes"]}/{item["actual_bytes"]}; '
                      f'CRC32 atteso/effettivo {item["expected_crc32"]}/{item["actual_crc32"]}')
    else:
        print("\nTutti i ReadingView attesi sono conformi; nessun HTML inatteso.")
    report = {
        "range": {"start_issue": args.start_issue, "end_issue": args.end_issue},
        "excluded_issues": sorted(EXCLUDED_ISSUES),
        "checked_issues": checked,
        "summary": {status: counts.get(status, 0) for status in STATUSES},
        "results": findings,
    }
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nReport JSON: {args.json_path}")
    return 1 if anomalies else 0


if __name__ == "__main__":
    sys.exit(main())
