#!/usr/bin/env python3
"""
Import native Cinefex ReadingView HTML files from the exact sources declared
in issues/<n>/reading.js. Run from the root of a clean clone of
espdav/cinefex-reader-ita on branch main.

Only issues 5-10 and 41-172 are processed. Issues 1-4 and 11-40 are excluded.
Each new HTML is byte/CRC32-verified before it is committed and pushed.
Verified files are committed/pushed immediately and are NEVER removed by a
later failure. Existing files are never overwritten.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from pathlib import Path, PurePosixPath

REPO = "espdav/cinefex-reader-ita"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/main"
USER_AGENT = "Cinefex-ReadingView-one-time-import/1.0"


def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run(["git", *args], text=True, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f"git {' '.join(args)} fallito:\n{p.stderr.strip()}")
    return p


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=90) as response:
        return response.read()


def parse_reading_js(data: bytes, issue: int) -> dict:
    text = data.decode("utf-8-sig")
    match = re.fullmatch(
        r"\s*(?:window\.)?CINEFEX_READING\s*=\s*(\{.*\})\s*;?\s*",
        text,
        flags=re.S,
    )
    if not match:
        raise ValueError(f"issues/{issue}/reading.js: formato inatteso")
    obj = json.loads(match.group(1))
    if obj.get("issue") != issue or not isinstance(obj.get("articles"), list):
        raise ValueError(f"issues/{issue}/reading.js: identità/struttura non valida")
    return obj


def source_parts(url: str) -> tuple[str, str | None]:
    parsed = urllib.parse.urlsplit(url)
    path = parsed.path
    match = re.search(r"(?i)(.*?\.zip)(?:/(.*))?$", path)
    if match:
        zip_path = match.group(1)
        member = urllib.parse.unquote(match.group(2) or "")
        archive_url = urllib.parse.urlunsplit(
            (parsed.scheme, parsed.netloc, zip_path, "", "")
        )
        if not member:
            raise ValueError(f"URL ZIP senza percorso HTML interno: {url}")
        return archive_url, member
    return url, None


def crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def verify(data: bytes, expected_bytes: int, expected_crc: int) -> bool:
    return len(data) == expected_bytes and crc32(data) == expected_crc


def zip_member_bytes(archive_data: bytes, member: str, source_url: str) -> bytes:
    target = str(PurePosixPath(member))
    if target.startswith("../") or target.startswith("/"):
        raise ValueError(f"Percorso ZIP non sicuro: {member}")
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
        tmp.write(archive_data)
        zip_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(zip_path) as zf:
            names = zf.namelist()
            normalized = {name.replace("\\", "/"): name for name in names}
            actual = normalized.get(target)
            if actual is None:
                # A basename fallback is permitted only when unique in the archive.
                basename = PurePosixPath(target).name
                matches = [n for n in names if PurePosixPath(n.replace("\\", "/")).name == basename]
                if len(matches) != 1:
                    raise FileNotFoundError(
                        f"Elemento ZIP non trovato in modo univoco: {target} ({source_url})"
                    )
                actual = matches[0]
            info = zf.getinfo(actual)
            if info.is_dir():
                raise ValueError(f"Elemento ZIP è una directory: {actual}")
            return zf.read(actual)
    finally:
        zip_path.unlink(missing_ok=True)


def commit_and_push(root: Path, relpath: str) -> None:
    run_git("add", "--", relpath)
    staged = run_git("diff", "--cached", "--name-only").stdout.splitlines()
    if staged != [relpath]:
        raise RuntimeError(
            f"Indice Git inatteso prima del commit: {staged}; interruzione per sicurezza"
        )
    run_git("commit", "-m", f"assets: add verified ReadingView {relpath}")
    run_git("push", "origin", "main")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="scarica/verifica senza scrivere o fare push")
    parser.add_argument("--start-issue", type=int, default=5)
    parser.add_argument("--end-issue", type=int, default=172)
    args = parser.parse_args()

    root = Path.cwd()
    if not (root / ".git").exists():
        raise RuntimeError("Eseguire lo script dalla root del clone Git.")
    branch = run_git("branch", "--show-current").stdout.strip()
    if branch != "main":
        raise RuntimeError(f"Il branch corrente è {branch!r}, non 'main'.")
    if run_git("status", "--porcelain").stdout.strip():
        raise RuntimeError("Working tree non pulito: nessun file sarà modificato.")
    run_git("pull", "--ff-only", "origin", "main")

    issues = [n for n in range(args.start_issue, args.end_issue + 1)
              if 5 <= n <= 10 or 41 <= n <= 172]
    if not issues:
        raise RuntimeError("Intervallo senza fascicoli autorizzati.")

    totals = {"already_valid": 0, "added": 0, "failed": 0, "skipped_existing": 0}
    failures: list[str] = []

    for issue in issues:
        print(f"\n=== Fascicolo {issue} ===", flush=True)
        try:
            reading_data = http_bytes(f"{RAW_BASE}/issues/{issue}/reading.js")
            reading = parse_reading_js(reading_data, issue)
            articles = [a for a in reading["articles"]
                        if a.get("format") == "native" and a.get("source")]
            if not articles:
                print("Nessuna fonte native dichiarata.")
                continue

            # Group all entries from the same ZIP so each archive is downloaded once.
            archive_cache: dict[str, bytes] = {}
            for article in articles:
                source = article["source"]
                expected_bytes = int(article["sourceBytes"])
                expected_crc = int(article["sourceCrc"])
                decoded_source_path = urllib.parse.unquote(urllib.parse.urlsplit(source).path)
                basename = PurePosixPath(decoded_source_path).name
                if not basename.lower().endswith(".html"):
                    raise ValueError(f"Nome HTML inatteso: {basename}")
                relpath = f"issues/{issue}/assets/{basename}"
                destination = root / relpath

                if destination.exists():
                    existing = destination.read_bytes()
                    if verify(existing, expected_bytes, expected_crc):
                        print(f"GIÀ PRESENTE E VERIFICATO: {relpath}")
                        totals["already_valid"] += 1
                    else:
                        print(f"ESISTENTE MA NON CONFORME (non sovrascritto): {relpath}")
                        totals["skipped_existing"] += 1
                        totals["failed"] += 1
                        failures.append(f"{relpath}: asset preesistente non conforme")
                    continue

                locator, member = source_parts(source)
                if member is None:
                    data = http_bytes(locator)
                else:
                    if locator not in archive_cache:
                        print(f"Download ZIP: {locator}")
                        archive_cache[locator] = http_bytes(locator)
                    data = zip_member_bytes(archive_cache[locator], member, source)

                if not verify(data, expected_bytes, expected_crc):
                    actual = (len(data), crc32(data))
                    expected = (expected_bytes, expected_crc)
                    raise ValueError(
                        f"Integrità non conforme per {relpath}: "
                        f"bytes/CRC effettivi={actual}, attesi={expected}"
                    )

                print(f"VERIFICATO: {relpath} ({len(data)} bytes, CRC32 {crc32(data)})")
                if args.dry_run:
                    totals["added"] += 1
                    continue

                destination.parent.mkdir(parents=True, exist_ok=True)
                # Exclusive creation: never overwrite a file that appeared meanwhile.
                with destination.open("xb") as out:
                    out.write(data)
                # Re-read the exact file that will be committed.
                stored = destination.read_bytes()
                if not verify(stored, expected_bytes, expected_crc):
                    destination.unlink(missing_ok=True)
                    raise ValueError(f"Verifica post-scrittura fallita: {relpath}")

                # One file per commit/push: a later failure cannot remove this verified file.
                commit_and_push(root, relpath)
                totals["added"] += 1
                print(f"CARICATO SU origin/main E CONSERVATO: {relpath}")

        except Exception as exc:
            totals["failed"] += 1
            failures.append(f"issue {issue}: {exc}")
            print(f"ERRORE fascicolo {issue}: {exc}", file=sys.stderr)
            # Continue to later issues; verified/pushed files are intentionally retained.
            continue

    print("\n=== RIEPILOGO ===")
    for key, value in totals.items():
        print(f"{key}: {value}")
    if failures:
        print("\nProblemi:")
        for failure in failures:
            print(f"- {failure}")
        print("\nI ReadingView nuovi già caricati e verificati restano nel branch.")
        print("Nessun rollback rimuove file verificati; gli asset preesistenti non sono toccati.")
        return 2
    print("\nImportazione completata senza errori.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"INTERRUZIONE SICURA: {exc}", file=sys.stderr)
        print("Nessun asset verificato e già caricato viene rimosso.", file=sys.stderr)
        raise SystemExit(1)
