#!/usr/bin/env python3
"""Read, validate, and stage Italian labels for the reader's related-franchise links."""
from __future__ import annotations
import json
from pathlib import Path
from translation_prompt import build_related_titles_prompt,parse_related_titles_response

RELATED_PATH=Path("assets/data/index-related.js")
MAPPING_PATH=Path("scripts/indexing/data/franchise-translations-it.json")

def _load_assignment(path:Path,variable:str)->dict:
    raw=path.read_text(encoding="utf-8"); marker=f"window.{variable}="
    if marker not in raw: raise ValueError(f"{path}: expected {marker}")
    try: return json.loads(raw.split(marker,1)[1].strip().removesuffix(";"))
    except json.JSONDecodeError as exc: raise ValueError(f"{path}: invalid JSON") from exc

def related_names_for_issue(data:dict,issue:int)->list[str]:
    stories=data.get(str(issue),{})
    if not isinstance(stories,dict): raise ValueError(f"Issue {issue}: invalid related-story map")
    names=[]
    for story in stories.values():
        if not isinstance(story,dict): raise ValueError(f"Issue {issue}: invalid related-story record")
        values=story.get("f",[])
        if not isinstance(values,list) or any(not isinstance(v,str) or not v.strip() for v in values):
            raise ValueError(f"Issue {issue}: invalid related-title list")
        for value in values:
            if value not in names: names.append(value)
    return names

def plan_related_translations(root:Path,issue:int)->dict:
    path=root/RELATED_PATH
    if not path.is_file(): return {"names":[],"missing":[],"mapping":{},"prompt":""}
    related=_load_assignment(path,"CINEFEX_RELATED")
    names=related_names_for_issue(related,issue)
    mapping_path=root/MAPPING_PATH
    mapping=json.loads(mapping_path.read_text(encoding="utf-8")) if mapping_path.exists() else {}
    if not isinstance(mapping,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in mapping.items()):
        raise ValueError("Related-title translation mapping is invalid")
    missing=[name for name in names if name not in mapping]
    return {"names":names,"missing":missing,"mapping":mapping,
            "prompt":build_related_titles_prompt(issue,missing) if missing else ""}

def build_related_changes(root:Path,translated:dict[str,str],*,issue:int|None=None,allow_existing_overwrite:bool=False)->dict[str,bytes]:
    mapping_path=root/MAPPING_PATH
    mapping=json.loads(mapping_path.read_text(encoding="utf-8")) if mapping_path.exists() else {}
    if not isinstance(mapping,dict): raise ValueError("Related-title translation mapping is invalid")
    original_mapping=dict(mapping)
    if not translated and not mapping_path.exists(): return {}
    for source,value in translated.items():
        if source in mapping and mapping[source]!=value and not allow_existing_overwrite:
            raise ValueError(f"Refusing to overwrite an existing related-title translation: {source}")
        if not isinstance(value,str) or not value.strip(): raise ValueError(f"Invalid related-title translation: {source}")
        mapping[source]=value
    related_path=root/RELATED_PATH
    related=_load_assignment(related_path,"CINEFEX_RELATED")
    original_related=json.loads(json.dumps(related))
    story_groups=related.values() if issue is None else [related.get(str(issue),{})]
    for stories in story_groups:
        for story in stories.values():
            names=story.get("f",[])
            if names and all(name in mapping for name in names):
                story["f_it"]=[mapping[name] for name in names]
            else:
                story.pop("f_it",None)
    related_source=related_path.read_text(encoding="utf-8")
    comment=related_source.split("\n",1)[0]
    changes={}
    if mapping != original_mapping:
        changes[MAPPING_PATH.as_posix()]=(json.dumps(mapping,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    if related != original_related:
        changes[RELATED_PATH.as_posix()]=(comment+"\nwindow.CINEFEX_RELATED="+json.dumps(related,ensure_ascii=False,separators=(",",":"))+";\n").encode("utf-8")
    return changes
