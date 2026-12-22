#!/usr/bin/env python3
"""Importazione una tantum dei ReadingView HTML dichiarati nei reading.js.

Include ogni formato con source, sourceBytes e sourceCrc. Verifica prima
origin/main e non sovrascrive mai file remoti o locali; recupera i file locali
già scaricati se conformi, altrimenti scarica da archive.org. Ogni HTML nuovo
viene verificato, pubblicato con commit separato e riletto da origin/main per
una seconda verifica byte length/CRC32. Gli issue 11–40 e 1–4 sono esclusi.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from pathlib import Path, PurePosixPath

REPO = "espdav/cinefex-reader-ita"
BRANCH = "main"
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}"
USER_AGENT = "Cinefex-ReadingView-one-time-import/2.0"
RETRIES = 4
ALLOWED_HOSTS = {"archive.org", "www.archive.org"}


class PushFailure(RuntimeError):
    """Il push è fallito: interrompere per non proseguire con working tree sporco."""


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run(["git", *args], text=True, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f"git {' '.join(args)} fallito: {p.stderr.strip()}")
    return p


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
    match = re.fullmatch(
        r"\s*(?:window\.)?CINEFEX_READING\s*=\s*(\{.*\})\s*;?\s*",
        text, re.S,
    )
    if not match:
        raise ValueError(f"issues/{issue}/reading.js: assegnazione JSON non riconosciuta")
    obj = json.loads(match.group(1))
    if obj.get("issue") != issue or not isinstance(obj.get("articles"), list):
        raise ValueError(f"issues/{issue}/reading.js: identità/struttura non valida")
    return obj


def crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def verified(data: bytes, size: int, crc: int) -> bool:
    return len(data) == size and crc32(data) == crc


def split_source(source: str) -> tuple[str, str | None]:
    parsed = urllib.parse.urlsplit(source)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in ALLOWED_HOSTS:
        raise ValueError(f"source non autorizzata (richiesto HTTPS archive.org): {source}")
    decoded_path = urllib.parse.unquote(parsed.path)
    match = re.match(r"^(.*?\.zip)(?:/(.*))?$", decoded_path, re.I)
    if match:
        archive_path, member = match.group(1), match.group(2) or ""
        if not member or not member.lower().endswith((".html", ".htm")):
            raise ValueError(f"membro ZIP assente o non HTML: {source}")
        encoded_archive_path = urllib.parse.quote(archive_path, safe="/:@!$&'()*+,;=-._~")
        archive_url = urllib.parse.urlunsplit(
            (parsed.scheme, parsed.netloc, encoded_archive_path, "", "")
        )
        return archive_url, member
    if not decoded_path.lower().endswith((".html", ".htm")):
        raise ValueError(f"source diretta non HTML: {source}")
    return source, None


def extract_member(archive_data: bytes, member: str) -> bytes:
    wanted = str(PurePosixPath(member))
    if wanted.startswith("/") or ".." in PurePosixPath(wanted).parts:
        raise ValueError(f"percorso ZIP non sicuro: {member}")
    with zipfile.ZipFile(io.BytesIO(archive_data)) as archive:
        names = archive.namelist()
        normalized = {n.replace("\\", "/").lstrip("./"): n for n in names}
        actual = normalized.get(wanted.lstrip("./"))
        if actual is None:
            base = PurePosixPath(wanted).name
            matches = [n for n in names if PurePosixPath(n.replace("\\", "/")).name == base]
            if len(matches) != 1:
                raise FileNotFoundError(f"membro ZIP non trovato in modo univoco: {member}")
            actual = matches[0]
        if actual.endswith("/"):
            raise ValueError(f"il membro ZIP è una directory: {actual}")
        return archive.read(actual)


def fetch_remote_asset(relpath: str, cache_key: str = "precheck") -> bytes | None:
    encoded_path = urllib.parse.quote(relpath, safe="/")
    url = f"{RAW}/{encoded_path}?verify={urllib.parse.quote(cache_key)}"
    last = None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"}
            )
            with urllib.request.urlopen(req, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                # Raw GitHub può propagare il nuovo commit con ritardo.
                # Verificare tramite API prima di concludere che il file manchi.
                last = exc
                break
            last = exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
        if attempt + 1 < RETRIES:
            time.sleep(2 ** attempt)

    api_url = (
        f"https://api.github.com/repos/{REPO}/contents/{encoded_path}"
        f"?ref={BRANCH}"
    )
    try:
        req = urllib.request.Request(
            api_url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as response:
            metadata = json.loads(response.read().decode("utf-8"))
        if metadata.get("type") != "file" or not metadata.get("content"):
            raise RuntimeError(f"risposta GitHub Contents API inattesa per {relpath}")
        return base64.b64decode(metadata["content"], validate=True)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(
            f"verifica remota fallita via raw GitHub e Contents API per {relpath}: {exc}"
        ) from exc
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError) as exc:
        raise RuntimeError(
            f"verifica remota fallita via raw GitHub e Contents API per {relpath}: {exc}"
        ) from exc

def validate_worktree(start_issue: int, end_issue: int) -> None:
    staged = git("diff", "--cached", "--name-only").stdout.splitlines()
    if staged:
        raise RuntimeError(f"indice Git già staged: {staged}")
    tracked_changes = git("status", "--porcelain", "--untracked-files=no").stdout.strip()
    if tracked_changes:
        raise RuntimeError("modifiche a file tracciati: riallineare il Codespace prima dell'importazione")
    for line in git("status", "--porcelain", "--untracked-files=all").stdout.splitlines():
        if not line.startswith("?? "):
            raise RuntimeError(f"stato Git inatteso: {line}")
        path = line[3:]
        match = re.fullmatch(r"issues/(\d+)/assets/[^/]+", path)
        if not match:
            raise RuntimeError(f"file non tracciato fuori dalle cartelle ReadingView: {path}")
        issue = int(match.group(1))
        if not (5 <= issue <= 10 or 41 <= issue <= 172) or not (start_issue <= issue <= end_issue):
            raise RuntimeError(f"file non tracciato fuori dall'intervallo autorizzato: {path}")


def commit_and_push(relpath: str) -> str:
    # Commit e push riguardano esclusivamente il singolo HTML verificato.
    staged_before = git("diff", "--cached", "--name-only").stdout.splitlines()
    if staged_before:
        raise RuntimeError(f"indice Git già staged: {staged_before}")
    git("add", "--", relpath)
    staged = git("diff", "--cached", "--name-only").stdout.splitlines()
    if staged != [relpath]:
        raise RuntimeError(f"indice Git inatteso: {staged}; commit annullato")
    git("commit", "-m", f"assets: add verified ReadingView {relpath}")
    commit_sha = git("rev-parse", "HEAD").stdout.strip()
    pushed = git("push", "origin", BRANCH, check=False)
    if pushed.returncode:
        raise PushFailure(
            "push rifiutato. Script interrotto immediatamente; il commit locale "
            f"{commit_sha} e il file verificato sono conservati.\n{pushed.stderr.strip()}"
        )
    return commit_sha


def verify_published_asset(relpath: str, size: int, crc: int, commit_sha: str) -> None:
    remote = fetch_remote_asset(relpath, commit_sha)
    if remote is None:
        raise PushFailure(f"file non reperibile su origin/main dopo il push: {relpath}")
    if not verified(remote, size, crc):
        raise PushFailure(
            f"verifica post-commit non conforme per {relpath}: "
            f"ottenuti {len(remote)} bytes/CRC32 {crc32(remote)}, attesi {size}/{crc}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="controlla file remoti/locali e fonti mancanti senza scrivere o fare push")
    parser.add_argument("--start-issue", type=int, default=5)
    parser.add_argument("--end-issue", type=int, default=172)
    args = parser.parse_args()
    if args.start_issue < 1 or args.end_issue > 172 or args.start_issue > args.end_issue:
        raise ValueError("intervallo non valido: usare issue da 1 a 172")

    root = Path.cwd()
    if not (root / ".git").exists():
        raise RuntimeError("eseguire dalla root del clone Git")
    if git("branch", "--show-current").stdout.strip() != BRANCH:
        raise RuntimeError("il branch corrente deve essere main")
    validate_worktree(args.start_issue, args.end_issue)
    git("pull", "--ff-only", "origin", BRANCH)
    validate_worktree(args.start_issue, args.end_issue)

    issues = [n for n in range(args.start_issue, args.end_issue + 1)
              if 5 <= n <= 10 or 41 <= n <= 172]
    totals = {"already_valid": 0, "new_verified": 0, "uploaded": 0,
              "failed": 0, "without_source_metadata": 0}
    failures: list[str] = []
    zip_cache: dict[str, bytes] = {}

    for issue in issues:
        print(f"\n=== Fascicolo {issue} ===", flush=True)
        try:
            reading = parse_reading(fetch(f"{RAW}/issues/{issue}/reading.js"), issue)
        except Exception as exc:
            totals["failed"] += 1
            failures.append(f"issue {issue}: reading.js: {exc}")
            print(f"ERRORE reading.js: {exc}", file=sys.stderr, flush=True)
            continue

        for article in reading["articles"]:
            source = article.get("source")
            size, crc = article.get("sourceBytes"), article.get("sourceCrc")
            if not source or size is None or crc is None:
                totals["without_source_metadata"] += 1
                continue
            try:
                size, crc = int(size), int(crc)
                if size <= 0 or not 0 <= crc <= 0xFFFFFFFF:
                    raise ValueError("sourceBytes/sourceCrc fuori intervallo")
                locator, member = split_source(source)
                decoded_path = urllib.parse.unquote(urllib.parse.urlsplit(source).path)
                basename = PurePosixPath(decoded_path).name
                if not basename.lower().endswith((".html", ".htm")):
                    raise ValueError(f"basename non HTML: {basename}")
                rel = f"issues/{issue}/assets/{basename}"
                dest = root / rel

                remote_payload = fetch_remote_asset(rel)
                if remote_payload is not None:
                    if not verified(remote_payload, size, crc):
                        raise PushFailure(
                            f"file già presente su origin/main ma non conforme; "
                            f"importazione arrestata senza sovrascrittura: {rel}"
                        )
                    if dest.exists() and not verified(dest.read_bytes(), size, crc):
                        raise PushFailure(
                            f"file locale omonimo non conforme; il file remoto resta intatto: {rel}"
                        )
                    print(f"GIÀ PRESENTE SU origin/main E VERIFICATO: {rel}", flush=True)
                    totals["already_valid"] += 1
                    continue

                if dest.exists():
                    payload = dest.read_bytes()
                    if not verified(payload, size, crc):
                        raise PushFailure(
                            f"file locale preesistente non conforme; non sovrascritto: {rel}"
                        )
                    print(f"RECUPERATO FILE LOCALE GIÀ VERIFICATO: {rel}", flush=True)
                elif member is None:
                    payload = fetch(locator)
                else:
                    if locator not in zip_cache:
                        print(f"Download ZIP: {locator}", flush=True)
                        zip_cache[locator] = fetch(locator)
                    payload = extract_member(zip_cache[locator], member)

                if not verified(payload, size, crc):
                    raise ValueError(
                        f"integrità non conforme per {rel}: "
                        f"ottenuti {len(payload)} bytes/CRC32 {crc32(payload)}, "
                        f"attesi {size}/{crc}"
                    )
                print(f"VERIFICATO PRIMA DEL COMMIT: {rel} ({size} bytes, CRC32 {crc})", flush=True)
                totals["new_verified"] += 1
                if args.dry_run:
                    continue

                if not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with dest.open("xb") as output:
                        output.write(payload)
                if not verified(dest.read_bytes(), size, crc):
                    raise ValueError(f"verifica locale post-scrittura fallita: {rel}")

                commit_sha = commit_and_push(rel)
                verify_published_asset(rel, size, crc, commit_sha)
                totals["uploaded"] += 1
                print(
                    f"COMMIT {commit_sha[:12]} PUBBLICATO E VERIFICATO SU origin/main: {rel}",
                    flush=True,
                )
            except PushFailure:
                raise
            except Exception as exc:
                totals["failed"] += 1
                label = f"issue {issue}, articolo {article.get('id', '?')}: {exc}"
                failures.append(label)
                print(f"ERRORE: {label}", file=sys.stderr, flush=True)
                continue

    print("\n=== RIEPILOGO ===")
    for key, value in totals.items():
        print(f"{key}: {value}")
    if failures:
        for failure in failures:
            print(f"- {failure}")
        print("I file già caricati e verificati restano nel branch; nessun asset esistente è stato sovrascritto.")
        return 2
    print("Operazione conclusa senza errori.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"INTERRUZIONE SICURA: {exc}", file=sys.stderr)
        raise SystemExit(1)
