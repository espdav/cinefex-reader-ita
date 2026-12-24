#!/usr/bin/env python3
"""Build non-overwriting Italian page records from validated translation output."""
from __future__ import annotations
import json,os
from pathlib import Path

def build_page_record(issue:int,article:dict,source_file:str,source_page:dict,translated_page:dict)->dict:
    page=str(source_page.get("page",""))
    if not page.isdigit() or str(int(page))!=page: raise ValueError(f"Invalid source page identity: {page!r}")
    if translated_page.get("page")!=page: raise ValueError(f"Translated page identity mismatch: {page}")
    paragraphs,captions,heading=translated_page.get("paragraphs"),translated_page.get("captions"),translated_page.get("heading")
    if not isinstance(paragraphs,list) or not isinstance(captions,list): raise ValueError(f"Issue {issue} page {page}: paragraphs/captions must be arrays")
    if not isinstance(heading,str): raise ValueError(f"Issue {issue} page {page}: heading must be a string")
    source_paragraphs=source_page.get("paragraphs",[])
    if len(paragraphs)!=len(source_paragraphs): raise ValueError(f"Issue {issue} page {page}: paragraph count mismatch")
    if any(not isinstance(v,str) or (src.strip() and not v.strip()) or (not src.strip() and v.strip()) for v,src in zip(paragraphs,source_paragraphs,strict=True)): raise ValueError(f"Issue {issue} page {page}: empty, unexpected, or invalid paragraph")
    source_captions=source_page.get("captions",[])
    if len(captions)!=len(source_captions): raise ValueError(f"Issue {issue} page {page}: caption count mismatch")
    source_footers=source_page.get("footers",[])
    footers=translated_page.get("footers",[])
    if not isinstance(source_footers,list) or not isinstance(footers,list) or len(footers)!=len(source_footers):
        raise ValueError(f"Issue {issue} page {page}: footer count mismatch")
    for original,value in zip(source_footers,footers,strict=True):
        if not isinstance(value,str) or (original.strip() and not value.strip()) or (not original.strip() and value.strip()):
            raise ValueError(f"Issue {issue} page {page}: empty, unexpected, or invalid footer")
    for original,value in zip(source_captions,captions,strict=True):
        if not isinstance(value,str) or (original.strip() and not value.strip()) or (not original.strip() and value.strip()):
            raise ValueError(f"Issue {issue} page {page}: empty, unexpected, or invalid caption")
    source_heading=source_page.get("source_heading","")
    if not isinstance(source_heading,str) or bool(source_heading.strip())!=bool(heading.strip()):
        raise ValueError(f"Issue {issue} page {page}: heading presence mismatch")
    record={"issue":issue,"page":page,"source_file":source_file,"source_heading":source_heading}
    if heading.strip():
        author=article.get("author","")
        if not isinstance(author,str): raise ValueError(f"Issue {issue} page {page}: invalid article author")
        record["heading"]=heading
        if author: record["byline"]=author
    record["translation"]="\n\n".join(paragraphs); record["captions"]=captions\n    if source_footers: record["footers"]=footers
    types=source_page.get("paragraph_types")
    if types is not None:
        classes=source_page.get("paragraph_classes",[""]*len(paragraphs))
        if not isinstance(types,list) or len(types)!=len(paragraphs) or any(t not in ("p","h2") for t in types):
            raise ValueError(f"Issue {issue} page {page}: invalid paragraph type mapping")
        if not isinstance(classes,list) or len(classes)!=len(paragraphs) or any(c not in ("","credit","caption","question") for c in classes):
            raise ValueError(f"Issue {issue} page {page}: invalid paragraph class mapping")
        record["blocks"]=[{"type":kind,"text":text,**({"class":cls} if cls else {})}
                          for kind,text,cls in zip(types,paragraphs,classes,strict=True)]
    record["translation_status"]="full_page_translation" if paragraphs or heading.strip() or any(v.strip() for v in footers) else "caption_translation"
    if not paragraphs and not any(c.strip() for c in captions) and not heading.strip() and not any(v.strip() for v in footers):
        raise ValueError(f"Issue {issue} page {page}: no translatable content")
    return record

def write_translation_records(root:Path,issue:int,article:dict,source_file:str,source_pages:list[dict],translated_pages:list[dict])->list[Path]:
    if not isinstance(issue,int) or issue<1: raise ValueError("Issue number must be a positive integer")
    if not source_file or Path(source_file).is_absolute() or ".." in Path(source_file).parts: raise ValueError("Source file must be a safe repository-relative path")
    if len(source_pages)!=len(translated_pages) or not source_pages: raise ValueError("Source and translated page counts must be equal and non-empty")
    records=[build_page_record(issue,article,source_file,s,t) for s,t in zip(source_pages,translated_pages,strict=True)]
    ids=[r["page"] for r in records]
    if len(ids)!=len(set(ids)): raise ValueError("Duplicate page identities in translation chunk")
    directory=root/"content/it/issues"/str(issue)/"pages"; directory.mkdir(parents=True,exist_ok=True)
    targets=[directory/f"{int(page):03d}.json" for page in ids]
    collisions=[p for p in targets if p.exists()]
    if collisions: raise FileExistsError("Refusing to overwrite existing translation record(s): "+", ".join(p.name for p in collisions))
    created=[]
    try:
        for target,record in zip(targets,records,strict=True):
            payload=(json.dumps(record,ensure_ascii=False,indent=2)+"\n").encode()
            fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o644); created.append(target)
            with os.fdopen(fd,"wb") as stream: stream.write(payload); stream.flush(); os.fsync(stream.fileno())
    except Exception:
        for path in created:
            try: path.unlink()
            except FileNotFoundError: pass
        raise
    return targets
