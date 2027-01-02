"""A temporary view of the repository for the tests: real sources, invented progress.

The tests must not depend on how far the translation is: it changes every hour, and a test that fails for this reason says nothing
about the code. The sources are linked and never written."""
from __future__ import annotations
import json,shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TEXTS=("AGENTS.md","ROADMAP.md","CHANGELOG.md")


def linked_repository(target:Path,states:dict[int,dict]|None=None,keep_pages:tuple[int,...]=())->Path:
    """Every issue is untranslated, except for the given states and for the issues whose real pages are kept."""
    (target/"content/it/issues").mkdir(parents=True); (target/"scripts/indexing/data").mkdir(parents=True); (target/"scripts/reader-view").mkdir()
    for name in ("issues","assets"): (target/name).symlink_to(ROOT/name)
    for name in ("scripts/reader-view/data",): (target/name).symlink_to(ROOT/name)
    for name in (*TEXTS,"scripts/indexing/data/franchise-translations-it.json"): shutil.copy(ROOT/name,target/name)
    real=json.loads((ROOT/"content/it/manifest.json").read_text(encoding="utf-8"))["issues"]; issues={}
    for number in range(1,173):
        entry={"status":"not_started","translated_pages":[],"verified":False,"translation_complete":False}
        if number in keep_pages:
            shutil.copytree(ROOT/"content/it/issues"/str(number),target/"content/it/issues"/str(number))
            entry.update(status="in_progress",translated_pages=real[str(number)]["translated_pages"])
        entry.update((states or {}).get(number,{})); issues[str(number)]=entry
        if entry["translation_complete"] and not entry["translated_pages"]:
            pages=target/"content/it/issues"/str(number)/"pages"; pages.mkdir(parents=True)
            (pages/"999.json").write_text(json.dumps({"issue":number,"page":"999"}),encoding="utf-8"); entry.update(status="in_progress",translated_pages=["999"])
    (target/"content/it/manifest.json").write_text(json.dumps({"total_issues":172,"completed_issues":0,"issues":issues}),encoding="utf-8")
    return target
