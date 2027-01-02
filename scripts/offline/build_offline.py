#!/usr/bin/env python3
"""Pack the files that «Modalità offline» (RD-15) stores: the whole Reader, apart from images and videos.

Run by the Pages workflow; the result (offline/) is not committed. A pack is made of 10 digits (length of the list), the
list {path: [offset, length]} and the files one after the other. Its name contains its checksum: a pack that has not changed
is not downloaded again. The extension is .txt because GitHub Pages compresses text only."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ISSUES = range(1, 173)
SHELL = ["index.html", "titles.html", "search.html", "session.html", "assets/app.webmanifest", "assets/css", "assets/js",
         "assets/icons", "assets/vendor/pdf-lib.min.js", "assets/data/catalog.js", "content/it/manifest.json",
         "diagnostics/rd13/reader-cache-loader.js"]
SEARCH = "assets/data/search"
OUT = "offline"
LARGEST = 4_000_000  # A group is divided here: a device holds one pack at a time in memory.


def files_in(root: Path, names: list[str]) -> list[Path]:
    found = []
    for name in names:
        path = root / name
        if not path.exists():
            raise FileNotFoundError(path)
        found += [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
    return sorted(set(found), key=lambda p: p.relative_to(root).as_posix())


def pack(root: Path, files: list[Path]) -> bytes:
    index, parts, at = {}, [], 0
    for path in files:
        body = path.read_bytes()
        index[path.relative_to(root).as_posix()] = [at, len(body)]
        parts.append(body)
        at += len(body)
    head = json.dumps(index, separators=(",", ":")).encode()
    return b"%010d" % len(head) + head + b"".join(parts)


def divided(files: list[Path]) -> list[list[Path]]:
    parts, size = [[]], 0
    for path in files:
        length = path.stat().st_size
        if parts[-1] and size + length > LARGEST:
            parts.append([])
            size = 0
        parts[-1].append(path)
        size += length
    return parts


def fonts(root: Path) -> list[dict]:
    """The four fonts of the pages: they are on Archive.org and are never copied into the repository."""
    text = (root / f"issues/{ISSUES[-1]}/data.js").read_text(encoding="utf-8")
    assets = json.loads(text.split("=", 1)[1].strip().rstrip(";"))["localAssets"]
    return [{"url": url, "size": meta["size"], "crc32": meta["crc"]} for url, meta in sorted(assets.items()) if url.endswith(".otf")]


def groups_of(root: Path) -> list[tuple[str, list[Path]]]:
    """The order of the download. The names must match `groupOf` in assets/js/offline-core.js."""
    prototype = [p.relative_to(root).as_posix() for name in ("rd17", "rd20") for p in (root / "diagnostics" / name).glob("*.js")]
    groups = [("shell", files_in(root, SHELL + prototype))]
    data = [p.relative_to(root).as_posix() for p in (root / "assets/data").iterdir() if p.is_file() and p.name != "catalog.js"]
    groups.append(("data", files_in(root, data)))
    for issue in ISSUES:
        names = [f"issues/{issue}", f"{SEARCH}/text/{issue}.js"]
        if (root / f"content/it/issues/{issue}").is_dir():
            names.append(f"content/it/issues/{issue}")
        groups.append((f"issue-{issue}", files_in(root, names)))
    groups.append(("search", files_in(root, [f"{SEARCH}/meta.js", f"{SEARCH}/words"])))
    if (root / SEARCH / "it").is_dir():
        groups.append(("search-it", files_in(root, [f"{SEARCH}/it"])))
    return groups


def build(root: Path) -> dict:
    out = root / OUT
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():
        old.unlink()
    packs = []
    for group, files in groups_of(root):
        for number, part in enumerate(divided(files)):
            body = pack(root, part)
            digest = hashlib.sha256(body).hexdigest()
            name = f"{group}.{number}"
            file = f"{name}.{digest[:16]}.txt"
            (out / file).write_bytes(body)
            packs.append({"name": name, "group": group, "first": part[0].relative_to(root).as_posix(), "file": file,
                          "size": len(body), "sha256": digest})
    manifest = {"schemaVersion": 2, "packs": packs, "fonts": fonts(root)}
    (out / "index.json").write_text(json.dumps(manifest, separators=(",", ":")), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
    print(f"{len(result['packs'])} packs, {sum(p['size'] for p in result['packs']) / 1e6:.1f} MB + {len(result['fonts'])} fonts")
