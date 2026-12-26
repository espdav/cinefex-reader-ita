#!/usr/bin/env python3
"""Pack the files that «Modalità offline» (RD-15, RD-17 prototype) stores: one file for the shared parts, one per issue.

Run by the Pages workflow; the result (diagnostics/rd17/offline/) is not committed. A pack is made of 10 digits (length of
the list), the list {path: [offset, length]} and the files one after the other. Its name contains its checksum: a pack that
has not changed is not downloaded again. The extension is .txt because GitHub Pages compresses text only."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ISSUES = [1, 12, 132]  # The issues of the prototype. The whole Reader: range(1, 173), about 230 MB (85 to download).
SHELL = ["index.html", "assets/app.webmanifest", "assets/css", "assets/js", "assets/icons", "assets/vendor/pdf-lib.min.js",
         "assets/data/browse-media.js", "assets/data/catalog.js", "assets/data/pdf-catalog.js", "content/it/manifest.json",
         "diagnostics/rd13/reader-cache-loader.js"]
OUT = "diagnostics/rd17/offline"


def files_in(root: Path, names: list[str]) -> list[Path]:
    found = []
    for name in names:
        path = root / name
        if not path.exists():
            raise FileNotFoundError(path)
        found += [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
    return sorted(set(found))


def pack(root: Path, files: list[Path]) -> bytes:
    index, parts, at = {}, [], 0
    for path in files:
        body = path.read_bytes()
        index[path.relative_to(root).as_posix()] = [at, len(body)]
        parts.append(body)
        at += len(body)
    head = json.dumps(index, separators=(",", ":")).encode()
    return b"%010d" % len(head) + head + b"".join(parts)


def fonts(root: Path) -> list[dict]:
    """The four fonts of the pages: they are on Archive.org and are never copied into the repository."""
    text = (root / f"issues/{ISSUES[-1]}/data.js").read_text(encoding="utf-8")
    assets = json.loads(text.split("=", 1)[1].strip().rstrip(";"))["localAssets"]
    return [{"url": url, "size": meta["size"], "crc32": meta["crc"]} for url, meta in sorted(assets.items()) if url.endswith(".otf")]


def build(root: Path) -> dict:
    out = root / OUT
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():
        old.unlink()
    code = [str(p.relative_to(root)) for p in (root / "diagnostics/rd17").glob("*.js")]
    groups = [("shell", files_in(root, SHELL + code))]
    for issue in ISSUES:
        names = [f"issues/{issue}", f"assets/data/search/text/{issue}.js"]
        if (root / f"content/it/issues/{issue}").is_dir():
            names.append(f"content/it/issues/{issue}")
        groups.append((f"issue-{issue}", files_in(root, names)))
    packs = []
    for name, files in groups:
        body = pack(root, files)
        digest = hashlib.sha256(body).hexdigest()
        file = f"{name}.{digest[:16]}.txt"
        (out / file).write_bytes(body)
        packs.append({"name": name, "file": file, "size": len(body), "sha256": digest})
    manifest = {"schemaVersion": 1, "packs": packs, "fonts": fonts(root)}
    (out / "index.json").write_text(json.dumps(manifest, separators=(",", ":")), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
    print(", ".join(f"{p['name']} {p['size'] / 1e6:.1f} MB" for p in result["packs"]), f"+ {len(result['fonts'])} fonts")
