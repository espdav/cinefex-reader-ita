#!/usr/bin/env python3
"""Bump the shared reader.js cache key in every issue page, exactly once."""
from __future__ import annotations
import argparse
from pathlib import Path

OLD="../../assets/js/reader.js?v=inline2"
NEW="../../assets/js/reader.js?v=inline3"

def bump_reader_cache(root:Path)->list[Path]:
    issues=root/"issues"
    changed=[]
    for directory in sorted((p for p in issues.iterdir() if p.is_dir() and p.name.isdigit()),key=lambda p:int(p.name)):
        path=directory/"index.html"
        if not path.is_file(): raise ValueError(f"Issue {directory.name}: index.html is missing")
        source=path.read_text(encoding="utf-8")
        old_count=source.count(OLD); new_count=source.count(NEW)
        if old_count>1 or new_count>1: raise ValueError(f"Issue {directory.name}: duplicate reader.js cache reference")
        if old_count==1:
            path.write_text(source.replace(OLD,NEW),encoding="utf-8")
            changed.append(path)
        elif new_count!=1:
            raise ValueError(f"Issue {directory.name}: expected exactly one known reader.js cache reference")
    if len(list(p for p in issues.iterdir() if p.is_dir() and p.name.isdigit()))!=172:
        raise ValueError("Expected exactly 172 issue directories; refusing a partial cache migration")
    return changed

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args()
    try: changed=bump_reader_cache(args.root)
    except (OSError,ValueError) as exc:
        print(f"Reader cache migration blocked: {exc}"); return 2
    print(f"Updated reader.js cache reference in {len(changed)} issue pages.")
    return 0
if __name__=="__main__": raise SystemExit(main())
