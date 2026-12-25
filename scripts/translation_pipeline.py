#!/usr/bin/env python3
"""Prepare one sequential issue for the cloud translation agent without side effects."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from translation_agent import audit,load_json
from translation_prompt import build_story_titles_prompt,build_article_titles_prompt,build_translation_prompt,chunk_translation_pages
from translation_source import extract_issue_native_sources
from indexed_translation_source import extract_issue_indexed_sources
from translation_executor import (
    _validate_existing_record,_footer_translations_complete,_legacy_footer_split,
    PREFIX_REPAIR_ALLOWLIST,
)
from translation_related import plan_related_translations
from page_refs import canonical_page_ref,page_filename,page_from_filename,page_sort_key

def _assignment(path:Path,variable:str)->dict:
    source=path.read_text(encoding="utf-8"); marker=f"window.{variable}="
    if not source.startswith(marker): raise ValueError(f"{path}: expected {marker} assignment")
    try: return json.loads(source[len(marker):].strip().removesuffix(";"))
    except json.JSONDecodeError as exc: raise ValueError(f"{path}: invalid {variable} JSON") from exc

def prepare_issue(root:Path)->dict:
    report=audit(root); issue=report.get("candidate_issue")
    if report.get("source_coverage_blocked"):
        return {**report,"mode":"prepare-dry-run","model_invoked":False,"writes_performed":False}
    if issue is None:
        return {"mode":"prepare-dry-run","candidate_issue":None,"pending_page_count":0,
                "model_invoked":False,"writes_performed":False}
    existing_dir=root/"content/it/issues"/str(issue)/"pages"
    existing={page_from_filename(p.stem) for p in existing_dir.glob("*.json") if p.is_file()} if existing_dir.exists() else set()
    config=_assignment(root/"issues"/str(issue)/"reading.js","CINEFEX_READING")
    extracted=extract_issue_indexed_sources(root,issue) if 11<=issue<=40 else extract_issue_native_sources(root,issue)
    metadata={str(a.get("id")):a for a in config.get("articles",[])}
    pending_by_article=[]; paragraph_repairs_by_article=[]; footer_pending_by_article=[]
    seen=set(); legacy_footer_migration_pages=[]
    for item in extracted:
        article_id=str(item["article_id"]); source_meta=metadata.get(article_id)
        if source_meta is None: raise ValueError(f"Issue {issue}: extracted article {article_id} is absent from reading.js")
        pages=[]; repair_pages=[]; footer_pages=[]
        article={"id":article_id,"title":source_meta.get("title",""),"author":source_meta.get("author","")}
        for page in item["pages"]:
            ref=canonical_page_ref(page["page"])
            if ref in seen: raise ValueError(f"Issue {issue}: duplicate source page {ref} across articles")
            seen.add(ref)
            if ref in existing:
                checkpoint=root/"content/it/issues"/str(issue)/"pages"/f"{page_filename(ref)}.json"
                record=load_json(checkpoint)
                translated_count=_validate_existing_record(
                    record,issue,item["source_file"],page,
                    allow_prefix_repair=(issue,ref) in PREFIX_REPAIR_ALLOWLIST,
                )
                legacy_footer=_legacy_footer_split(record,page)
                if legacy_footer is not None:
                    legacy_footer_migration_pages.append(ref)
                elif not _footer_translations_complete(record,page):
                    footer_pages.append({**page,"source_heading":"","paragraphs":[],"captions":[]})
                if translated_count<len(page.get("paragraphs",[])):
                    repair_pages.append({
                        **page,"source_heading":"",
                        "paragraphs":page["paragraphs"][translated_count:],
                        "captions":[],"footers":[],
                    })
            else:
                pages.append(page)
        if pages: pending_by_article.append({"article":article,"source_file":item["source_file"],"pages":pages})
        if repair_pages: paragraph_repairs_by_article.append({"article":article,"source_file":item["source_file"],"pages":repair_pages})
        if footer_pages: footer_pending_by_article.append({"article":article,"source_file":item["source_file"],"pages":footer_pages})
    if existing-seen:
        raise ValueError(f"Issue {issue}: existing page checkpoints are outside authorized source coverage: {sorted(existing-seen,key=page_sort_key)}")
    orphaned=sorted(existing-seen,key=page_sort_key)
    if orphaned:
        return {"mode":"prepare-dry-run","candidate_issue":issue,"blocked_from_translation":True,"source_coverage_blocked":True,
                "source_review_blockers":[{"issue":issue,"orphaned_page_ids":orphaned,
                "reason":"Existing page records lack authorized source coverage; OCR and non-authorized sources are prohibited."}],
                "model_invoked":False,"writes_performed":False,
                "next_step":"Do not invoke the model. Resolve the authorized source mapping before continuing."}
    pending_count=sum(len(x["pages"]) for x in pending_by_article)
    paragraph_repair_count=sum(len(x["pages"]) for x in paragraph_repairs_by_article)
    paragraph_repair_block_count=sum(len(page.get("paragraphs",[])) for item in paragraph_repairs_by_article for page in item["pages"])
    pending_footer_count=sum(len(x["pages"]) for x in footer_pending_by_article)
    retroactive_review=False
    if issue in (1,2):
        manifest=load_json(root/"content/it/manifest.json")
        retroactive_review=manifest.get("issues",{}).get(str(issue),{}).get("editorial_review_complete") is False
    retro_review_only=retroactive_review and not pending_count and not paragraph_repair_count and not pending_footer_count and not legacy_footer_migration_pages
    if not pending_count and not paragraph_repair_count and not pending_footer_count and not legacy_footer_migration_pages and not retro_review_only:
        raise ValueError(f"Issue {issue}: no missing translatable source pages or checkpoint repairs remain but translation_complete is false; manual reconciliation is required")
    work_units=[]; paragraph_repair_work_units=[]; footer_work_units=[]
    for item in pending_by_article:
        for index,chunk in enumerate(chunk_translation_pages(issue,item["article"],item["pages"]),1):
            prompt=build_translation_prompt(issue,item["article"],chunk)
            work_units.append({"kind":"new_pages","article_id":item["article"]["id"],"chunk":index,
                               "pages":[p["page"] for p in chunk],"prompt_characters":len(prompt)})
    for item in paragraph_repairs_by_article:
        for index,chunk in enumerate(chunk_translation_pages(issue,item["article"],item["pages"]),1):
            prompt=build_translation_prompt(issue,item["article"],chunk)
            paragraph_repair_work_units.append({"article_id":item["article"]["id"],"chunk":index,
                                                "pages":[p["page"] for p in chunk],"prompt_characters":len(prompt)})
    for item in footer_pending_by_article:
        for index,chunk in enumerate(chunk_translation_pages(issue,item["article"],item["pages"]),1):
            prompt=build_translation_prompt(issue,item["article"],chunk)
            footer_work_units.append({"article_id":item["article"]["id"],"chunk":index,
                                      "pages":[p["page"] for p in chunk],"prompt_characters":len(prompt)})
    issue_data=_assignment(root/"issues"/str(issue)/"data.js","ISSUE"); stories=issue_data.get("stories")
    if not isinstance(stories,list) or any(not isinstance(s,dict) or not isinstance(s.get("title"),str) for s in stories):
        raise ValueError(f"Issue {issue}: invalid sidebar story metadata")
    story_titles=[s["title"] for s in stories]
    catalog=_assignment(root/"assets/data/catalog.js","CATALOG")
    matches=[x for x in catalog if isinstance(x,dict) and x.get("issue")==issue]
    if len(matches)!=1 or matches[0].get("stories")!=story_titles: raise ValueError(f"Issue {issue}: home and sidebar source story inventories differ")
    titles_prompt=build_story_titles_prompt(issue,story_titles)
    article_titles=[article.get("title","") for article in config.get("articles",[])]
    article_titles_prompt=build_article_titles_prompt(issue,article_titles)
    related_plan=plan_related_translations(root,issue)
    return {
      "mode":"prepare-dry-run","candidate_issue":issue,"retroactive_review":retroactive_review,"retroactive_review_only":retro_review_only,"retro_review_blockers":report.get("retro_review_blockers",[]),"source_coverage_blocked":False,"article_count":len(extracted),
      "source_page_count":len(seen),"existing_page_count":len(existing),
      "pending_page_count":pending_count,
      "pending_pages":[{"article_id":x["article"]["id"],"page":p["page"]} for x in pending_by_article for p in x["pages"]],
      "work_units":work_units,
      "pending_paragraph_repair_count":paragraph_repair_count,
      "pending_paragraph_repair_block_count":paragraph_repair_block_count,
      "paragraph_repair_pages":[{"article_id":x["article"]["id"],"page":p["page"]} for x in paragraph_repairs_by_article for p in x["pages"]],
      "paragraph_repair_work_units":paragraph_repair_work_units,
      "pending_footer_count":pending_footer_count,"footer_work_units":footer_work_units,
      "legacy_footer_migration_count":len(legacy_footer_migration_pages),
      "legacy_footer_migration_pages":legacy_footer_migration_pages,
      "story_count":len(story_titles),"story_prompt_characters":len(titles_prompt),
      "article_title_count":len(article_titles),"article_title_prompt_characters":len(article_titles_prompt),
      "related_title_count":len(related_plan["names"]),"related_missing_count":len(related_plan["missing"]),
      "related_prompt_characters":len(related_plan["prompt"]),
      "model_invoked":False,"writes_performed":False,
      "next_step":"Review every existing page record and metadata item; translate any missing source units, apply corrections, revalidate the complete issue, then commit atomically.",
    }

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--dry-run",action="store_true",required=True); parser.parse_args()
    try: result=prepare_issue(Path(__file__).resolve().parents[1])
    except (OSError,ValueError) as exc:
        print(json.dumps({"mode":"prepare-dry-run","blocked":True,"error":str(exc)},ensure_ascii=False,indent=2)); return 2
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
