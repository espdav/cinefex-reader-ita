#!/usr/bin/env python3
"""Refresh shared Reader content/runtime cache keys in every issue page."""
from __future__ import annotations
import argparse
from pathlib import Path

READER_CURRENT="../../assets/js/reader.js?v=inline3"
OLD_CONTENT="../../assets/js/reader-content.js?v=readerfix6"
NEW_CONTENT="../../assets/js/reader-content.js?v=readerfix7"
OLD_VIEW_OLDEST="../../assets/js/reading-view.js?v=complete3"
OLD_VIEW="../../assets/js/reading-view.js?v=complete4"
OLD_VIEW_EARLY="../../assets/js/reading-view.js?v=complete5"
OLD_VIEW_LAST="../../assets/js/reading-view.js?v=complete6"
NEW_VIEW="../../assets/js/reading-view.js?v=complete7"

def bump_reader_cache(root:Path)->list[Path]:
    issues=root/"issues"
    changed=[]
    for directory in sorted((p for p in issues.iterdir() if p.is_dir() and p.name.isdigit()),key=lambda p:int(p.name)):
        path=directory/"index.html"
        if not path.is_file(): raise ValueError(f"Issue {directory.name}: index.html is missing")
        source=path.read_text(encoding="utf-8")
        if source.count(READER_CURRENT)!=1:
            raise ValueError(f"Issue {directory.name}: reader.js cache key is not current")
        if source.count(OLD_CONTENT)>1 or source.count(NEW_CONTENT)>1:
            raise ValueError(f"Issue {directory.name}: duplicate reader-content.js cache reference")
        if source.count(OLD_VIEW_OLDEST)>1 or source.count(OLD_VIEW)>1 or source.count(OLD_VIEW_EARLY)>1 or source.count(OLD_VIEW_LAST)>1 or source.count(NEW_VIEW)>1:
            raise ValueError(f"Issue {directory.name}: duplicate reading-view.js cache reference")
        if source.count(NEW_CONTENT)==0 and source.count(OLD_CONTENT)!=1:
            raise ValueError(f"Issue {directory.name}: reader-content.js cache key is unknown")
        if source.count(NEW_VIEW)==0 and source.count(OLD_VIEW_OLDEST)+source.count(OLD_VIEW)+source.count(OLD_VIEW_EARLY)+source.count(OLD_VIEW_LAST)!=1:
            raise ValueError(f"Issue {directory.name}: reading-view.js cache key is unknown")
        updated=source.replace(OLD_CONTENT,NEW_CONTENT).replace(OLD_VIEW_OLDEST,NEW_VIEW).replace(OLD_VIEW,NEW_VIEW).replace(OLD_VIEW_EARLY,NEW_VIEW).replace(OLD_VIEW_LAST,NEW_VIEW)
        if updated!=source:
            path.write_text(updated,encoding="utf-8")
            changed.append(path)
    if len(list(p for p in issues.iterdir() if p.is_dir() and p.name.isdigit()))!=172:
        raise ValueError("Expected exactly 172 issue directories; refusing a partial cache migration")
    return changed

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args()
    try: changed=bump_reader_cache(args.root)
    except (OSError,ValueError) as exc:
        print(f"Reader cache migration blocked: {exc}"); return 2
    print(f"Updated Reader content/runtime cache references in {len(changed)} issue pages.")
    return 0
if __name__=="__main__": raise SystemExit(main())
