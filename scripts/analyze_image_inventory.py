#!/usr/bin/env python3
"""Offline inventory of image/media references in a Cinefex Reader checkout.

Reads only repository files. It does not download assets, modify application files,
run OCR, or inspect image pixels. Outputs exact URL occurrences, duplicate groups,
declared dimensions, page structures, galleries, ReadingView formats and preload hints.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

IMAGE_EXT = re.compile(r"\.(?:jpe?g|png|gif|webp|avif|bmp|tiff?|svg)(?:$|[?#])", re.I)
URL_IN_CSS = re.compile(r"url\(\s*['\"]?([^'\")]+)", re.I)
DIMENSION = re.compile(r"(?:^|;)\s*(width|height)\s*:\s*([0-9.]+)\s*(px)?", re.I)


def issue_number(path: Path) -> int | None:
    m = re.search(r"(?:^|/)issues/(\d+)/", path.as_posix())
    return int(m.group(1)) if m else None


def parse_window_json(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.search(r"window\.[A-Za-z_$][\w$]*\s*=\s*(\{.*\}|\[.*\])\s*;?\s*$", text, re.S)
    if not m:
        raise ValueError(f"Assegnazione JSON window.* non riconosciuta: {path}")
    return json.loads(m.group(1))


def css_dimensions(style: str) -> dict:
    out = {}
    for key, value, _unit in DIMENSION.findall(style or ""):
        out[key.lower()] = float(value)
    return out


class PageParser(HTMLParser):
    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.issue = issue_number(path)
        self.refs = []
        self.tags = collections.Counter()
        self.positioned = 0
        self.backgrounds = 0
        self.iframes = 0
        self.lazy = 0
        self.preloads = 0
        self.in_style = False

    def add(self, raw, kind, tag, attr, attrs, dims=None):
        if not raw:
            return
        raw = raw.strip()
        if not raw or raw.startswith(("data:", "blob:", "javascript:", "#")):
            return
        base = "https://inventory.invalid/" + self.path.parent.as_posix().strip("/") + "/"
        resolved = urljoin(base, raw)
        self.refs.append({
            "issue": self.issue,
            "file": self.path.as_posix(),
            "kind": kind,
            "tag": tag,
            "attribute": attr,
            "url": resolved,
            "raw_url": raw,
            "width_css_px": (dims or {}).get("width"),
            "height_css_px": (dims or {}).get("height"),
            "width_attr": attrs.get("width"),
            "height_attr": attrs.get("height"),
        })

    def handle_starttag(self, tag, attrs_list):
        attrs = dict(attrs_list)
        if tag.lower() == "style":
            self.in_style = True
        self.tags[tag] += 1
        style = attrs.get("style", "")
        dims = css_dimensions(style)
        if "position:absolute" in style.replace(" ", "").lower() or "position: absolute" in style.lower():
            self.positioned += 1
        if tag in ("iframe", "frame"):
            self.iframes += 1
            self.add(attrs.get("src") or attrs.get("data-src"), "iframe", tag, "src", attrs)
        if tag == "img":
            if attrs.get("loading", "").lower() == "lazy":
                self.lazy += 1
            for attr in ("data-media-src", "src", "data-src"):
                self.add(attrs.get(attr), "image", tag, attr, attrs, dims)
            if attrs.get("srcset"):
                for candidate in attrs["srcset"].split(","):
                    url = candidate.strip().split()[0] if candidate.strip() else ""
                    self.add(url, "image-srcset", tag, "srcset", attrs, dims)
        if tag == "source":
            self.add(attrs.get("src"), "media-source", tag, "src", attrs)
            if attrs.get("srcset"):
                for candidate in attrs["srcset"].split(","):
                    url = candidate.strip().split()[0] if candidate.strip() else ""
                    self.add(url, "image-srcset", tag, "srcset", attrs, dims)
        if tag == "video":
            self.add(attrs.get("poster"), "video-poster", tag, "poster", attrs)
        if tag == "link" and "preload" in attrs.get("rel", "").lower() and attrs.get("as") == "image":
            self.preloads += 1
            self.add(attrs.get("href"), "preload-image", tag, "href", attrs)
        background = attrs.get("data-media-background")
        if background:
            self.backgrounds += 1
            self.add(background, "background-image", tag, "data-media-background", attrs, dims)
        for url in URL_IN_CSS.findall(style):
            self.backgrounds += 1
            self.add(url, "background-image", tag, "style", attrs, dims)
        href = attrs.get("href", "")
        if tag == "a" and IMAGE_EXT.search(href):
            self.add(href, "internal-image-link", tag, "href", attrs)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag.lower() == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            for url in URL_IN_CSS.findall(data):
                self.backgrounds += 1
                self.add(url, "background-image", "style", "css", {}, {})


def walk_data_image_urls(value, issue, file, refs, path="$", key="", kind="catalog-image-reference"):
    if isinstance(value, dict):
        for child_key, child in value.items():
            walk_data_image_urls(child, issue, file, refs, f"{path}.{child_key}", str(child_key), kind)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            walk_data_image_urls(child, issue, file, refs, f"{path}[{i}]", key, kind)
    elif isinstance(value, str) and IMAGE_EXT.search(value):
        refs.append({"issue": issue, "file": file, "kind": kind,
                     "attribute": path, "url": value, "raw_url": value})


def walk_json_images(value, issue, file, refs, path="$", seen=None):
    if isinstance(value, dict):
        url = value.get("url")
        size = value.get("size")
        if isinstance(url, str) and (IMAGE_EXT.search(url) or isinstance(size, list)):
            dims = size if isinstance(size, list) and len(size) >= 2 else [None, None]
            refs.append({"issue": issue, "file": file, "kind": "readingview-image", "attribute": path + ".url",
                         "url": url, "raw_url": url, "width_declared": dims[0], "height_declared": dims[1]})
        for key, child in value.items():
            walk_json_images(child, issue, file, refs, f"{path}.{key}", seen)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            walk_json_images(child, issue, file, refs, f"{path}[{i}]", seen)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Repository root (default: current directory)")
    ap.add_argument("--output", type=Path, default=Path("docs/performance-baseline/image-inventory.json.gz"))
    args = ap.parse_args()
    root = args.root.resolve()
    issues_dir = root / "issues"
    if not issues_dir.is_dir():
        raise SystemExit(f"Cartella issues/ non trovata sotto {root}")

    refs = []
    issue_rows = []
    page_signatures = collections.Counter()
    formats = collections.Counter()
    source_count = 0
    article_count = 0
    gallery_pages = 0
    page_count = 0
    local_asset_entries = 0
    html_files = sorted(root.glob("*.html")) + sorted(issues_dir.glob("*/index.html")) + sorted(issues_dir.glob("*/pages/*.html"))
    reading_html = sorted(issues_dir.glob("*/assets/*ReadingView.html"))

    for data_path in sorted(issues_dir.glob("*/data.js")):
        issue = issue_number(data_path)
        data = parse_window_json(data_path)
        reading_path = data_path.with_name("reading.js")
        reading = parse_window_json(reading_path) if reading_path.exists() else {"articles": []}
        pages = data.get("pages", [])
        local_assets = data.get("localAssets", {})
        local_asset_entries += len(local_assets) if isinstance(local_assets, dict) else 0
        page_count += len(pages)
        gallery_pages += sum(bool(p.get("gallery")) for p in pages)
        for p in pages:
            if p.get("preview"):
                refs.append({"issue": issue, "file": data_path.relative_to(root).as_posix(), "kind": "page-preview",
                             "attribute": "pages[].preview", "url": p["preview"], "raw_url": p["preview"]})
        if isinstance(local_assets, dict):
            for url, meta in local_assets.items():
                refs.append({"issue": issue, "file": data_path.relative_to(root).as_posix(), "kind": "local-asset-map",
                             "attribute": "localAssets[key]", "url": url, "raw_url": url,
                             "asset_path": meta.get("path") if isinstance(meta, dict) else None,
                             "bytes_declared": meta.get("size") if isinstance(meta, dict) else None,
                             "crc32": meta.get("crc") if isinstance(meta, dict) else None})
        for url, meta in (data.get("mediaSources") or {}).items():
            if isinstance(meta, dict):
                refs.append({"issue": issue, "file": data_path.relative_to(root).as_posix(), "kind": "media-source-map",
                             "attribute": "mediaSources[key]", "url": meta.get("url") or url, "raw_url": meta.get("url") or url,
                             "bytes_declared": meta.get("bytes"), "crc32": meta.get("crc")})
        articles = reading.get("articles", [])
        for article in articles:
            article_count += 1
            fmt = article.get("format", "unspecified")
            formats[fmt] += 1
            if article.get("source"):
                source_count += 1
                refs.append({"issue": issue, "file": reading_path.relative_to(root).as_posix(), "kind": "readingview-source",
                             "attribute": f"articles[{article.get('id', '?')}].source", "url": article["source"],
                             "raw_url": article["source"], "bytes_declared": article.get("sourceBytes"),
                             "crc32": article.get("sourceCrc")})
            walk_json_images(article, issue, reading_path.relative_to(root).as_posix(), refs, f"articles[{article.get('id', '?')}]")
        groups = data.get("groups") or []
        group_values = groups.values() if isinstance(groups, dict) else groups if isinstance(groups, list) else []
        group_counts = [len(g.get("states", [])) for g in group_values if isinstance(g, dict)]
        issue_rows.append({"issue": issue, "pages": len(pages), "groups": len(data.get("groups") or {}),
                           "gallery_pages": sum(bool(p.get("gallery")) for p in pages),
                           "gallery_groups": sum(n > 1 for n in group_counts),
                           "articles": len(articles), "formats": dict(collections.Counter(a.get("format", "unspecified") for a in articles)),
                           "local_asset_entries": len(local_assets) if isinstance(local_assets, dict) else 0,
                           "readingview_sources": sum(bool(a.get("source")) for a in articles)})

    html_rows = []
    for path in html_files + reading_html:
        parser = PageParser(path.relative_to(root))
        parser.feed(path.read_text(encoding="utf-8", errors="replace"))
        refs.extend(parser.refs)
        signature = (parser.tags["img"], parser.backgrounds, parser.iframes, parser.positioned, parser.lazy, parser.preloads)
        page_signatures[signature] += 1
        html_rows.append({"issue": parser.issue, "file": path.relative_to(root).as_posix(),
                          "img_tags": parser.tags["img"], "backgrounds": parser.backgrounds,
                          "iframes": parser.iframes, "positioned_elements": parser.positioned,
                          "lazy_images": parser.lazy, "image_preloads": parser.preloads,
                          "signature": list(signature)})

    catalog_path = root / "assets/data/catalog.js"
    if catalog_path.exists():
        catalog_text = catalog_path.read_text(encoding="utf-8")
        cm = re.search(r"window\.CATALOG\s*=\s*(\[.*\])\s*;?\s*$", catalog_text, re.S)
        if cm:
            catalog = json.loads(cm.group(1))
            walk_data_image_urls(catalog, None, catalog_path.relative_to(root).as_posix(), refs, kind="catalog-image-reference")

    for css_path in sorted((root / "assets/css").rglob("*.css")) if (root / "assets/css").exists() else []:
        css = css_path.read_text(encoding="utf-8", errors="replace")
        for url in URL_IN_CSS.findall(css):
            refs.append({"issue": None, "file": css_path.relative_to(root).as_posix(),
                         "kind": "stylesheet-asset", "attribute": "url()", "url": url, "raw_url": url})

    browse_path = root / "assets/data/browse-media.js"
    browse_count = 0
    browse_bytes = 0
    if browse_path.exists():
        text = browse_path.read_text(encoding="utf-8")
        m = re.search(r"window\.BROWSE_SOURCES\s*=\s*(\{.*\})\s*;?\s*$", text, re.S)
        if m:
            browse = json.loads(m.group(1))
            browse_count = len(browse)
            browse_bytes = sum(v.get("size", 0) for v in browse.values() if isinstance(v, dict))
            for url, meta in browse.items():
                refs.append({"issue": issue_number(Path(meta.get("path", ""))) if meta.get("path") else None,
                             "file": browse_path.relative_to(root).as_posix(), "kind": "browse-source-map",
                             "attribute": "BROWSE_SOURCES[key]", "url": url, "raw_url": url,
                             "asset_path": meta.get("path"), "bytes_declared": meta.get("size"), "crc32": meta.get("crc")})

    js_string_image = re.compile(r"[\"']([^\"']+\.(?:jpe?g|png|gif|webp|avif|bmp|tiff?)(?:\?[^\"']*)?)[\"']", re.I)
    for js_path in sorted((root / "assets/js").rglob("*.js")) if (root / "assets/js").exists() else []:
        js_text = js_path.read_text(encoding="utf-8", errors="replace")
        for match in js_string_image.finditer(js_text):
            value = match.group(1)
            refs.append({"issue": None, "file": js_path.relative_to(root).as_posix(),
                         "kind": "javascript-image-reference", "attribute": "string-literal",
                         "url": value, "raw_url": value})

    image_asset_files = []
    for base_dir in [root / "assets", issues_dir]:
        if base_dir.exists():
            for asset_path in base_dir.rglob("*"):
                if asset_path.is_file() and IMAGE_EXT.search(asset_path.name):
                    image_asset_files.append({"file": asset_path.relative_to(root).as_posix(),
                                              "bytes": asset_path.stat().st_size,
                                              "issue": issue_number(asset_path)})

    by_url = collections.defaultdict(list)
    for ref in refs:
        by_url[ref["url"]].append(ref)
    duplicates = [{"url": url, "occurrences": len(items), "issues": sorted({x.get("issue") for x in items if x.get("issue") is not None}),
                   "kinds": dict(collections.Counter(x["kind"] for x in items))}
                  for url, items in by_url.items() if len(items) > 1]
    image_refs = [ref for ref in refs if IMAGE_EXT.search(ref["url"])]
    image_by_url = collections.defaultdict(list)
    for ref in image_refs:
        image_by_url[ref["url"]].append(ref)
    duplicate_images = [{"url": url, "occurrences": len(items),
                         "issues": sorted({x.get("issue") for x in items if x.get("issue") is not None}),
                         "kinds": dict(collections.Counter(x["kind"] for x in items))}
                        for url, items in image_by_url.items() if len(items) > 1]

    runtime_paths = [root / "assets/js/reader.js", root / "assets/js/remote-media.js",
                     root / "assets/js/local-source.js", root / "assets/js/reading-view.js",
                     root / "assets/js/reader-content.js", root / "assets/js/library.js",
                     root / "assets/js/browse-view.js", root / "assets/js/font-source.js"]
    runtime_patterns = {
        "dynamic_iframe_creation": r"createElement\(['\"]iframe['\"]\)",
        "aggregated_image_wait": r"Promise\.all\(jobs\)",
        "media_ready_signal": r"cinefexMediaReady",
        "page_change_signal": r"cinefexpagechange",
        "intersection_observer": r"IntersectionObserver",
        "image_decode": r"\.decode\(\)",
        "blob_url_lifecycle": r"URL\.createObjectURL|URL\.revokeObjectURL",
        "preload_or_prefetch": r"prefetch|preload|candidates\(\)",
        "cache_limits": r"maxPages|maxEstimatedBytes|LIMIT\s*=",
        "request_deduplication": r"inflight|new Map\(\)",
    }
    runtime = {}
    for path in runtime_paths:
        if path.exists():
            source = path.read_text(encoding="utf-8", errors="replace")
            runtime[path.relative_to(root).as_posix()] = [name for name, pattern in runtime_patterns.items()
                                                            if re.search(pattern, source, re.I)]

    external_image_refs = [x for x in image_refs if urlsplit(x.get("raw_url", x["url"])).scheme.lower() in ("http", "https")]
    image_scheme_groups = collections.defaultdict(list)
    for ref in image_refs:
        scheme = urlsplit(ref.get("raw_url", ref["url"])).scheme.lower() or "relative"
        image_scheme_groups[scheme].append(ref)
    image_scheme_summary = {
        scheme: {
            "occurrences": len(items),
            "unique_urls": len({x["url"] for x in items}),
            "duplicate_url_groups": sum(1 for n in collections.Counter(x["url"] for x in items).values() if n > 1),
            "duplicate_occurrences_beyond_first": sum(n - 1 for n in collections.Counter(x["url"] for x in items).values()),
        }
        for scheme, items in sorted(image_scheme_groups.items())
    }
    dimension_fields = ("width_declared", "height_declared", "width_css_px", "height_css_px", "width_attr", "height_attr")
    dimension_field_counts = {
        field: sum(1 for x in image_refs if x.get(field) not in (None, ""))
        for field in dimension_fields
    }
    image_dimension_counts = {
        "with_any_dimension": sum(1 for x in image_refs if any(x.get(k) not in (None, "") for k in dimension_fields)),
        **dimension_field_counts,
    }
    external_by_url = collections.Counter(x["url"] for x in external_image_refs)
    result = {
        "scope": "offline static repository scan; no downloads and no OCR",
        "issues": issue_rows,
        "summary": {"issues": len(issue_rows), "root_html_files": sum(1 for p in html_files if p.parent == root),
                    "issue_index_html_files": sum(1 for p in html_files if p.parent != root and p.name == "index.html"),
                    "page_html_files": sum(1 for p in html_files if p.parent.name == "pages"), "readingview_html_files": len(reading_html),
                    "declared_page_records": page_count, "gallery_page_records": gallery_pages,
                    "readingview_articles": article_count, "readingview_formats": dict(formats),
                    "articles_with_native_source": source_count, "local_asset_map_entries_sum": local_asset_entries,
                    "local_asset_map_image_entries": sum(1 for x in refs if x["kind"] == "local-asset-map" and IMAGE_EXT.search(x["url"])),
                    "browse_source_urls": browse_count, "browse_source_declared_bytes_sum": browse_bytes,
                    "all_reference_occurrences": len(refs), "exact_unique_urls_across_all_sources": len(by_url),
                    "image_reference_occurrences": len(image_refs), "exact_unique_image_urls": len(image_by_url),
                    "references_with_declared_dimensions": image_dimension_counts["with_any_dimension"],
                    "image_dimension_counts": image_dimension_counts,
                    "image_reference_schemes": image_scheme_summary,
                    "external_http_image_reference_occurrences": len(external_image_refs),
                    "external_http_unique_image_urls": len(external_by_url),
                    "external_http_duplicate_url_groups": sum(1 for n in external_by_url.values() if n > 1),
                    "external_http_duplicate_occurrences_beyond_first": sum(n - 1 for n in external_by_url.values()),
                    "image_asset_files_in_repository": len(image_asset_files),
                    "duplicate_url_groups": len(duplicates), "duplicate_url_occurrences_beyond_first": sum(len(v)-1 for v in by_url.values()),
                    "duplicate_image_url_groups": len(duplicate_images), "duplicate_image_occurrences_beyond_first": sum(len(v)-1 for v in image_by_url.values())},
        "runtime_loading_patterns": runtime,
        "image_asset_files": image_asset_files,
        "page_structure_signatures": [{"img_tags": k[0], "backgrounds": k[1], "iframes": k[2], "positioned_elements": k[3],
                                        "lazy_images": k[4], "image_preloads": k[5], "file_count": v}
                                       for k, v in page_signatures.most_common()],
        "references": refs,
        "duplicate_urls": duplicates,
        "duplicate_image_urls": duplicate_images,
        "html_pages": html_rows,
    }
    out = args.output if args.output.is_absolute() else root / args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if out.suffix == ".gz":
        with gzip.open(out, "wt", encoding="utf-8") as stream:
            stream.write(serialized)
    else:
        out.write_text(serialized, encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    print(f"Inventario completo scritto in: {out}")


if __name__ == "__main__":
    main()
