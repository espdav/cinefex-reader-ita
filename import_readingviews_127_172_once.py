#!/usr/bin/env python3
"""Importazione una tantum dei ReadingView HTML per gli issue 127–172.

Usa esclusivamente source/sourceBytes/sourceCrc dei reading.js del fork.
Scarica HTML diretti o estrae il solo membro HTML indicato negli ZIP.
Ogni file viene verificato, scritto in esclusiva e pubblicato con commit separato.
Gli errori sono isolati per articolo; i file già pubblicati e verificati restano.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import io
import zlib
import subprocess
from pathlib import Path, PurePosixPath

OWNER_REPO = "espdav/cinefex-reader-ita"
BRANCH = "main"
RAW = f"https://raw.githubusercontent.com/{OWNER_REPO}/{BRANCH}"
START, END = 127, 172
RETRIES = 4
USER_AGENT = "Cinefex-ReadingView-one-time-import/1.0"


def fetch(url: str) -> bytes:
    last = None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
            if attempt + 1 < RETRIES:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"download fallito dopo {RETRIES} tentativi: {url}: {last}")


def parse_reading(data: bytes, issue: int) -> dict:
    text = data.decode("utf-8-sig")
    match = re.search(r"window\.CINEFEX_READING\s*=\s*(\{.*\})\s*;?\s*$", text, re.S)
    if not match:
        raise ValueError(f"reading.js issue {issue}: assegnazione JSON non riconosciuta")
    obj = json.loads(match.group(1))
    if int(obj.get("issue", -1)) != issue or not isinstance(obj.get("articles"), list):
        raise ValueError(f"reading.js issue {issue}: struttura/numero fascicolo non valido")
    return obj


def crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def verified(data: bytes, size: int, crc: int) -> bool:
    return len(data) == size and crc32(data) == crc


def split_source(source: str) -> tuple[str, str | None]:
    parsed = urllib.parse.urlsplit(source)
    if parsed.scheme != "https" or parsed.netloc.lower() not in {"archive.org", "www.archive.org"}:
        raise ValueError(f"host/scheme non autorizzato: {source}")
    path = urllib.parse.unquote(parsed.path)
    marker = ".zip/"
    lower = path.lower()
    pos = lower.find(marker)
    if pos >= 0:
        archive_path = path[:pos + 4]
        member = path[pos + len(marker):]
        if not member.lower().endswith((".html", ".htm")):
            raise ValueError(f"membro ZIP non HTML: {member}")
        archive_url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, archive_path, "", ""))
        return archive_url, member
    if not path.lower().endswith((".html", ".htm")):
        raise ValueError(f"source non è HTML: {source}")
    return source, None


def commit_push(relpath: str) -> None:
    subprocess.run(["git", "add", "--", relpath], check=True)
    subprocess.run(["git", "commit", "-m", f"assets: import verified ReadingView {relpath}"], check=True)
    subprocess.run(["git", "push", "origin", BRANCH], check=True)


def main() -> int:
    root = Path.cwd()
    if not (root / ".git").exists():
        raise RuntimeError("eseguire dalla root del repository")
    branch = subprocess.check_output(["git", "branch", "--show-current"], text=True).strip()
    if branch != BRANCH:
        raise RuntimeError(f"branch corrente {branch!r}: richiesto {BRANCH!r}")
    if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip():
        raise RuntimeError("working tree non pulito: interrompo senza modificare file")
    totals = {"verified_existing": 0, "uploaded": 0, "failed": 0}
    failures: list[str] = []
    zip_cache: dict[str, bytes] = {}

    for issue in range(START, END + 1):
        print(f"\n=== Issue {issue} ===", flush=True)
        try:
            reading = parse_reading(fetch(f"{RAW}/issues/{issue}/reading.js"), issue)
        except Exception as exc:
            totals["failed"] += 1
            failures.append(f"issue {issue}: reading.js: {exc}")
            print(f"ERRORE reading.js: {exc}", file=sys.stderr)
            continue

        # Non filtrare per format: anche interactive/mank possono dichiarare
        # un ReadingView HTML nativo con impronte verificabili.
        for article in reading["articles"]:
            source = article.get("source")
            size, crc = article.get("sourceBytes"), article.get("sourceCrc")
            if not source or size is None or crc is None:
                continue
            try:
                size, crc = int(size), int(crc)
                locator, member = split_source(source)
                path_part = urllib.parse.unquote(urllib.parse.urlsplit(source).path)
                basename = PurePosixPath(path_part).name
                if not basename.lower().endswith((".html", ".htm")):
                    raise ValueError(f"basename non HTML: {basename}")
                rel = f"issues/{issue}/assets/{basename}"
                dest = root / rel

                if dest.exists():
                    if verified(dest.read_bytes(), size, crc):
                        print(f"GIÀ PRESENTE E VERIFICATO: {rel}")
                        totals["verified_existing"] += 1
                    else:
                        raise ValueError(f"asset preesistente non conforme; non sovrascritto: {rel}")
                    continue

                if member is None:
                    payload = fetch(locator)
                else:
                    if locator not in zip_cache:
                        print(f"Download ZIP: {locator}", flush=True)
                        zip_cache[locator] = fetch(locator)
                    with zipfile.ZipFile(io.BytesIO(zip_cache[locator])) as archive:
                        matches = [n for n in archive.namelist()
                                   if n.replace("\\", "/").lstrip("./") == member.lstrip("./")]
                        if len(matches) != 1:
                            raise ValueError(f"membro ZIP assente/ambiguo: {member}")
                        payload = archive.read(matches[0])

                if not verified(payload, size, crc):
                    raise ValueError(
                        f"CRC/bytes non conformi per {rel}: "
                        f"ottenuti {len(payload)}/{crc32(payload)}, attesi {size}/{crc}"
                    )

                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as out:
                    out.write(payload)
                if not verified(dest.read_bytes(), size, crc):
                    dest.unlink(missing_ok=True)
                    raise ValueError(f"verifica post-scrittura fallita: {rel}")

                # Un commit/push per file: i file già verificati restano in main
                # anche se un articolo successivo non riesce.
                commit_push(rel)
                totals["uploaded"] += 1
                print(f"CARICATO E VERIFICATO: {rel} ({size} bytes, CRC32 {crc})", flush=True)
            except Exception as exc:
                totals["failed"] += 1
                label = f"issue {issue}, articolo {article.get('id', '?')}: {exc}"
                failures.append(label)
                print(f"ERRORE: {label}", file=sys.stderr, flush=True)
                # Se il commit/push è fallito, non cancellare alla cieca:
                # il file resta locale per ispezione e non è dichiarato caricato.
                continue

    print("\n=== RIEPILOGO ===")
    for key, value in totals.items():
        print(f"{key}: {value}")
    if failures:
        print("Problemi:")
        for failure in failures:
            print(f"- {failure}")
        print("I file già pushati e verificati non vengono rimossi.")
        return 2
    print("Importazione completata senza errori.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"INTERRUZIONE SICURA: {exc}", file=sys.stderr)
        raise SystemExit(1)
