#!/usr/bin/env python3
"""Execute one complete issue with an injected translator and atomic local staging.

The module never chooses an AI provider. Production callers must pass the
isolated Copilot client only after external zero-cost and privacy gates pass.
"""
from __future__ import annotations
import json,os,tempfile
from pathlib import Path
from typing import Callable
from translation_agent import audit,load_json
from translation_prompt import build_translation_prompt,parse_translation_response,build_story_titles_prompt,parse_story_titles_response,chunk_translation_pages
from translation_source import extract_issue_native_sources
from indexed_translation_source import extract_issue_indexed_sources
from translation_writer import build_page_record
from translation_metadata import apply_story_title_translations

def _assignment(path:Path,variable:str):
    source=path.read_text(encoding="utf-8"); marker=f"window.{variable}="
    if not source.startswith(marker): raise ValueError(f"{path}: expected {marker} assignment")
    try: return json.loads(source[len(marker):].strip().removesuffix(";"))
    except json.JSONDecodeError as exc: raise ValueError(f"{path}: invalid {variable} JSON") from exc

def _record_path(root:Path,issue:int,page:str)->Path:
    return root/"content/it/issues"/str(issue)/"pages"/f"{int(page):03d}.json"

def _validate_existing_record(record:dict,issue:int,source_file:str,source_page:dict)->None:
    ref=str(source_page["page"])
    if not isinstance(record,dict) or str(record.get("issue"))!=str(issue) or str(record.get("page"))!=ref:
        raise ValueError(f"Issue {issue} page {ref}: existing checkpoint identity mismatch")
    if record.get("source_file")!=source_file or record.get("source_heading","")!=source_page.get("source_heading",""):
        raise ValueError(f"Issue {issue} page {ref}: existing checkpoint source mapping mismatch")
    translation=record.get("translation","")
    if not isinstance(translation,str): raise ValueError(f"Issue {issue} page {ref}: existing translation is invalid")
    source_heading=source_page.get("source_heading","")
    if bool(source_heading.strip())!=bool(str(record.get("heading","")).strip()):
        raise ValueError(f"Issue {issue} page {ref}: existing heading checkpoint is incomplete")
    translated_paragraphs=translation.split("\n\n") if translation else []
    source_paragraphs=source_page.get("paragraphs",[])
    if len(translated_paragraphs)!=len(source_paragraphs):
        raise ValueError(f"Issue {issue} page {ref}: existing paragraph checkpoint is incomplete")
    if any(not isinstance(value,str) or (source.strip() and not value.strip()) or
           (not source.strip() and value.strip())
           for value,source in zip(translated_paragraphs,source_paragraphs,strict=True)):
        raise ValueError(f"Issue {issue} page {ref}: existing paragraph checkpoint has empty or invented content")
    captions=record.get("captions",[])
    source_captions=source_page.get("captions",[])
    if not isinstance(captions,list):
        raise ValueError(f"Issue {issue} page {ref}: existing caption checkpoint is invalid")
    if len(captions)!=len(source_captions):
        if not (not captions and all(not value.strip() for value in source_captions)):
            raise ValueError(f"Issue {issue} page {ref}: existing caption checkpoint is incomplete")
    else:
        for original,value in zip(source_captions,captions,strict=True):
            if not isinstance(value,str) or (original.strip() and not value.strip()) or (not original.strip() and value.strip()):
                raise ValueError(f"Issue {issue} page {ref}: existing caption checkpoint is invalid")
    types=source_page.get("paragraph_types")
    if types is not None:
        blocks=record.get("blocks")
        if blocks is None and "h2" in types:
            raise ValueError(f"Issue {issue} page {ref}: existing checkpoint lacks required heading block mapping")
        if blocks is not None:
            if not isinstance(blocks,list) or len(blocks)!=len(types):
                raise ValueError(f"Issue {issue} page {ref}: existing indexed block checkpoint is incomplete")
            for source_type,block,text in zip(types,blocks,translated_paragraphs,strict=True):
                if not isinstance(block,dict) or block.get("type")!=source_type or block.get("text")!=text:
                    raise ValueError(f"Issue {issue} page {ref}: existing indexed block order/type mismatch")

def _load_extracted(root:Path,issue:int):
    config=_assignment(root/"issues"/str(issue)/"reading.js","CINEFEX_READING")
    extracted=extract_issue_indexed_sources(root,issue) if 11<=issue<=40 else extract_issue_native_sources(root,issue)
    metadata={str(item.get("id")):item for item in config.get("articles",[])}
    articles=[]; seen=set()
    for item in extracted:
        article_id=str(item["article_id"]); source_meta=metadata.get(article_id)
        if source_meta is None: raise ValueError(f"Issue {issue}: extracted article {article_id} is absent from reading.js")
        pages=item["pages"]
        for page in pages:
            ref=str(page["page"])
            if ref in seen: raise ValueError(f"Issue {issue}: duplicate source page {ref} across articles")
            seen.add(ref)
        articles.append({"article":{"id":article_id,"title":source_meta.get("title",""),"author":source_meta.get("author","")},
                         "source_file":item["source_file"],"pages":pages})
    return articles

def _story_sources(root:Path,issue:int):
    issue_data=_assignment(root/"issues"/str(issue)/"data.js","ISSUE")
    stories=issue_data.get("stories")
    if not isinstance(stories,list) or any(not isinstance(s,dict) or not isinstance(s.get("title"),str) for s in stories):
        raise ValueError(f"Issue {issue}: invalid sidebar story metadata")
    titles=[s["title"] for s in stories]
    catalog=_assignment(root/"assets/data/catalog.js","CATALOG")
    matches=[entry for entry in catalog if isinstance(entry,dict) and entry.get("issue")==issue]
    if len(matches)!=1 or matches[0].get("stories")!=titles:
        raise ValueError(f"Issue {issue}: home and sidebar source story inventories differ")
    existing_sidebar=[s.get("title_it") for s in stories]
    existing_home=matches[0].get("stories_it")
    if not titles: return titles,None
    if all(value is None for value in existing_sidebar) and existing_home is None: return titles,None
    if existing_sidebar==existing_home and all(isinstance(value,str) and value.strip() for value in existing_sidebar):
        return titles,list(existing_sidebar)
    raise ValueError(f"Issue {issue}: partial or inconsistent existing story title translations")

def _metadata_changes(root:Path,issue:int,titles:list[str])->dict[str,bytes]:
    if not titles: return {}
    with tempfile.TemporaryDirectory(prefix="cinefex-metadata-") as directory:
        tmp=Path(directory); issue_copy=tmp/"data.js"; catalog_copy=tmp/"catalog.js"
        issue_copy.write_bytes((root/"issues"/str(issue)/"data.js").read_bytes())
        catalog_copy.write_bytes((root/"assets/data/catalog.js").read_bytes())
        apply_story_title_translations(issue_copy,catalog_copy,issue,titles)
        return {
            f"issues/{issue}/data.js":issue_copy.read_bytes(),
            "assets/data/catalog.js":catalog_copy.read_bytes()
        }

def build_issue_changes(root:Path,issue:int,articles:list[dict],new_records:list[dict],titles:list[str])->dict[str,bytes]:
    expected={str(page["page"]) for item in articles for page in item["pages"]}
    if not expected: raise ValueError(f"Issue {issue}: no translatable source pages")
    existing_dir=root/"content/it/issues"/str(issue)/"pages"
    existing_ids=set()
    if existing_dir.exists():
        for path in existing_dir.glob("*.json"):
            if path.is_file() and path.stem.isdigit(): existing_ids.add(str(int(path.stem)))
    if not existing_ids<=expected:
        raise ValueError(f"Issue {issue}: existing page records outside authorized source coverage: {sorted(existing_ids-expected,key=int)}")
    new_ids=[str(record["page"]) for record in new_records]
    if len(new_ids)!=len(set(new_ids)) or set(new_ids)&existing_ids:
        raise ValueError(f"Issue {issue}: new page records collide with existing checkpoints")
    if existing_ids|set(new_ids)!=expected:
        missing=sorted(expected-(existing_ids|set(new_ids)),key=int)
        raise ValueError(f"Issue {issue}: incomplete page coverage: {missing}")
    changes={}
    for record in new_records:
        page_path=f"content/it/issues/{issue}/pages/{int(record['page']):03d}.json"
        changes[page_path]=(json.dumps(record,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    changes.update(_metadata_changes(root,issue,titles))
    manifest_path=root/"content/it/manifest.json"; manifest=load_json(manifest_path)
    entry=manifest.get("issues",{}).get(str(issue))
    if not isinstance(entry,dict) or entry.get("verified") is not False:
        raise ValueError(f"Issue {issue}: manifest is not eligible for translation production")
    entry["translated_pages"]=sorted(existing_ids|set(new_ids),key=int)
    entry["translation_complete"]=True
    entry["verified"]=False
    entry["status"]="in_progress"
    manifest["completed_issues"]=sum(1 for value in manifest["issues"].values() if value.get("verified") is True)
    changes["content/it/manifest.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    return changes

def apply_issue_changes(root:Path,changes:dict[str,bytes])->list[str]:
    created=[]; backups={}
    try:
        for relative,payload in changes.items():
            path=root/relative
            if path.exists():
                if relative.startswith(f"content/it/issues/") and relative.endswith(".json"):
                    raise FileExistsError(f"Refusing to overwrite existing page checkpoint: {relative}")
                backups[relative]=path.read_bytes()
                descriptor,temp_name=tempfile.mkstemp(prefix=f".{path.name}.",dir=path.parent)
                try:
                    with os.fdopen(descriptor,"wb") as stream: stream.write(payload); stream.flush(); os.fsync(stream.fileno())
                    os.replace(temp_name,path)
                except Exception:
                    try: os.unlink(temp_name)
                    except FileNotFoundError: pass
                    raise
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o644)
                created.append(relative)
                with os.fdopen(descriptor,"wb") as stream: stream.write(payload); stream.flush(); os.fsync(stream.fileno())
    except Exception:
        for relative in created:
            try: (root/relative).unlink()
            except FileNotFoundError: pass
        for relative,payload in backups.items():
            path=root/relative
            descriptor,temp_name=tempfile.mkstemp(prefix=f".{path.name}.rollback.",dir=path.parent)
            with os.fdopen(descriptor,"wb") as stream: stream.write(payload); stream.flush(); os.fsync(stream.fileno())
            os.replace(temp_name,path)
        raise
    return list(changes)

def execute_issue(root:Path,translator:Callable[[str],str],*,apply:bool=False)->dict:
    report=audit(root); issue=report.get("candidate_issue")
    if issue is None: return {"candidate_issue":None,"model_invoked":False,"writes_performed":False,"sequence_complete":True}
    articles=_load_extracted(root,issue)
    existing_dir=root/"content/it/issues"/str(issue)/"pages"
    existing={}
    for item in articles:
        for page in item["pages"]:
            path=_record_path(root,issue,str(page["page"]))
            if path.is_file():
                record=load_json(path); _validate_existing_record(record,issue,item["source_file"],page)
                existing[str(page["page"])]=record
    new_records=[]; calls=0
    for item in articles:
        pending=[page for page in item["pages"] if str(page["page"]) not in existing]
        if not pending: continue
        for chunk in chunk_translation_pages(issue,item["article"],pending):
            prompt=build_translation_prompt(issue,item["article"],chunk)
            response=translator(prompt); calls+=1
            translated=parse_translation_response(response,chunk)
            for source_page,translated_page in zip(chunk,translated,strict=True):
                new_records.append(build_page_record(issue,item["article"],item["source_file"],source_page,translated_page))
    source_titles,existing_titles=_story_sources(root,issue)
    if existing_titles is None and source_titles:
        title_response=translator(build_story_titles_prompt(issue,source_titles)); calls+=1
        titles=parse_story_titles_response(title_response,source_titles)
    else:
        titles=existing_titles or []
    changes=build_issue_changes(root,issue,articles,new_records,titles)
    if not apply:
        return {"candidate_issue":issue,"article_count":len(articles),"existing_page_count":len(existing),
                "new_page_count":len(new_records),"story_count":len(source_titles),"translator_calls":calls,
                "model_invoked":calls>0,"writes_performed":False,"staged_file_count":len(changes),
                "translation_complete_after_commit":True}
    written=apply_issue_changes(root,changes)
    return {"candidate_issue":issue,"article_count":len(articles),"existing_page_count":len(existing),
            "new_page_count":len(new_records),"story_count":len(source_titles),"translator_calls":calls,
            "model_invoked":calls>0,"writes_performed":True,"written_files":written,
            "translation_complete_after_commit":True}

ROOT = Path(__file__).resolve().parents[1]

def main()->int:
    import argparse
    import os
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute",action="store_true",required=True,
                        help="required: perform one complete issue only after explicit zero-cost/privacy gates")
    parser.parse_args()
    required={
        "CINEFEX_TRANSLATION_LIVE_ENABLED":"true",
        "COPILOT_ZERO_COST_CONFIRMED":"I_CONFIRM_ZERO_COST_ONLY",
        "COPILOT_PRIVACY_OPT_OUT_CONFIRMED":"I_CONFIRM_TRAINING_OPT_OUT",
    }
    for name,value in required.items():
        if os.environ.get(name)!=value:
            print(json.dumps({"blocked":True,"reason":f"required gate {name} is not confirmed",
                              "model_invoked":False,"writes_performed":False}))
            return 2
    if not os.environ.get("GITHUB_TOKEN"):
        print(json.dumps({"blocked":True,"reason":"isolated Copilot Requests token is unavailable",
                          "model_invoked":False,"writes_performed":False}))
        return 2
    try:
        from copilot_translation import run_copilot_prompt
        result=execute_issue(ROOT,run_copilot_prompt,apply=True)
    except (OSError,ValueError,RuntimeError) as exc:
        print(json.dumps({"blocked":True,"error":str(exc),"model_invoked":False,"writes_performed":False},
                         ensure_ascii=False))
        return 2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
