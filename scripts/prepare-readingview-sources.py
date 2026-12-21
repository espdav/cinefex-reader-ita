#!/usr/bin/env python3
"""Download and verify missing native Reading View HTML from declared source URLs."""
from __future__ import annotations
import json
import re
import sys
import time
import urllib.request
import zlib
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CONFIG = re.compile(r"^\s*window\.CINEFEX_READING\s*=\s*(\{.*\})\s*;?\s*$", re.DOTALL)

def read_config(path: Path) -> dict:
    match = CONFIG.match(path.read_text(encoding="utf-8"))
    if not match:
        raise RuntimeError(f"Cannot parse {path.relative_to(ROOT)}")
    return json.loads(match.group(1))

def source_filename(source: str) -> str:
    """Return the HTML basename after decoding ZIP-internal path separators."""
    parsed = urlsplit(source)
    if parsed.scheme.lower() != "https":
        raise ValueError("invalid HTTPS source")
    decoded_path = unquote(parsed.path)
    name = decoded_path.rsplit("/", 1)[-1]
    if (
        not name
        or name in {".", ".."}
        or "/" in name
        or "\\\\" in name
        or Path(name).name != name
        or not name.lower().endswith(".html")
        or any(ord(char) < 32 for char in name)
    ):
        raise ValueError("invalid source filename")
    return name


def validate(data: bytes, article: dict, target: Path) -> None:
    expected_size, expected_crc = article.get("sourceBytes"), article.get("sourceCrc")
    actual_crc = zlib.crc32(data) & 0xFFFFFFFF
    if not isinstance(expected_size, int) or not isinstance(expected_crc, int):
        raise RuntimeError(f"Missing source fingerprint: {target.relative_to(ROOT)}")
    if len(data) != expected_size or actual_crc != expected_crc:
        raise RuntimeError(
            f"Fingerprint mismatch {target.relative_to(ROOT)}: "
            f"bytes {len(data)}/{expected_size}, CRC32 {actual_crc}/{expected_crc}"
        )

def fetch(url: str, expected_size: int) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "CinefexReaderSourceBuilder/1.0"})
    error = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read(expected_size + 1)
        except Exception as exc:
            error = exc
            if attempt < 3:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Download failed for declared source {url}: {error}")

def main() -> int:
    downloaded = validated = 0
    failures = []
    issues = sorted((p for p in (ROOT / "issues").iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name))
    for issue_dir in issues:
        config_path = issue_dir / "reading.js"
        if not config_path.is_file():
            continue
        config = read_config(config_path)
        for article in config.get("articles", []):
            if article.get("format") != "native":
                continue
            source = article.get("source")
            if not isinstance(source, str):
                failures.append(f"Issue {issue_dir.name}, article {article.get('id')}: invalid HTTPS source")
                continue
            try:
                name = source_filename(source)
            except ValueError as exc:
                failures.append(f"Issue {issue_dir.name}, article {article.get('id')}: {exc}")
                continue
            target = issue_dir / "assets" / name
            try:
                if target.is_file():
                    data = target.read_bytes()
                else:
                    size = article.get("sourceBytes")
                    if not isinstance(size, int):
                        raise RuntimeError("missing sourceBytes")
                    data = fetch(source, size)
                    validate(data, article, target)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    temporary = target.with_suffix(target.suffix + ".tmp")
                    temporary.write_bytes(data)
                    temporary.replace(target)
                    downloaded += 1
                validate(data, article, target)
                validated += 1
            except Exception as exc:
                failures.append(f"Issue {issue_dir.name}, article {article.get('id')}: {exc}")
    print(f"Native Reading View: {validated} validated, {downloaded} downloaded.")
    if failures:
        print("Source preparation errors:", file=sys.stderr)
        print("\n".join("- " + item for item in failures), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
