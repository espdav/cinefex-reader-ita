#!/usr/bin/env python3
"""Execute one complete issue with Gemini and atomic local staging.

The provider client is isolated in gemini_translation.py; production is fail-closed.
"""
from __future__ import annotations
import hashlib,json,os,tempfile,re
from pathlib import Path
from typing import Callable
from translation_agent import audit,load_json,pending_pages,select_next_issue
from translation_prompt import build_translation_prompt,parse_translation_response,build_story_titles_prompt,parse_story_titles_response,build_article_titles_prompt,parse_article_titles_response,chunk_translation_pages,MAX_TRANSLATION_PROMPT_CHARACTERS,missing_vfx_terms,term_problems
from translation_source import extract_issue_native_sources
from indexed_translation_source import extract_issue_indexed_sources
from translation_writer import build_page_record
from translation_metadata import story_title_sources,split_story_titles,apply_story_title_translations,apply_article_title_translations
from translation_self_review import EditorialReviewError
from translation_context import NOTE,article_text,read_article,with_context
from translation_related import plan_related_translations,build_related_changes
from translation_language import is_untranslated,untranslated_blocks
from translation_titles import WORKS,official,title_problem,glossary,left_in_english
from page_refs import canonical_page_ref,issue_page_ref,page_filename,page_from_filename,page_sort_key

# This one pre-existing issue 3 checkpoint was manually verified as a complete
# prefix of the source; only its missing trailing paragraphs may be appended.
PREFIX_REPAIR_ALLOWLIST = {(3, "52")}

def _assignment(path:Path,variable:str):
    source=path.read_text(encoding="utf-8"); marker=f"window.{variable}="
    if not source.startswith(marker): raise ValueError(f"{path}: expected {marker} assignment")
    try: return json.loads(source[len(marker):].strip().removesuffix(";"))
    except json.JSONDecodeError as exc: raise ValueError(f"{path}: invalid {variable} JSON") from exc

def _record_path(root:Path,issue:int,page:str)->Path:
    return root/"content/it/issues"/str(issue)/"pages"/f"{page_filename(page)}.json"

def _legacy_footer_split(record:dict,source_page:dict):
    """Recognize legacy records that stored footer translations after body paragraphs."""
    source_footers=source_page.get("footers",[])
    existing_footers=record.get("footers")
    if not isinstance(source_footers,list) or not source_footers or existing_footers not in (None,[]):
        return None
    translation=record.get("translation")
    if not isinstance(translation,str):
        return None
    parts=translation.split("\n\n") if translation else []
    body_count=len(source_page.get("paragraphs",[]))
    if len(parts)!=body_count+len(source_footers):
        return None
    if any(not isinstance(value,str) or (original.strip() and not value.strip()) or
           (not original.strip() and value.strip())
           for original,value in zip(source_footers,parts[body_count:],strict=True)):
        return None
    return parts[:body_count],parts[body_count:]


def _validate_existing_record(record:dict,issue:int,source_file:str,source_page:dict,*,allow_prefix_repair:bool=False)->int:
    ref=str(source_page["page"])
    if not isinstance(record,dict) or str(record.get("issue"))!=str(issue) or str(record.get("page"))!=ref:
        raise ValueError(f"Issue {issue} page {ref}: existing checkpoint identity mismatch")
    import re
    normalize_heading=lambda value:" ".join(re.sub(r"\s+"," ",str(value).replace("—"," ")).casefold().split())
    if record.get("source_file")!=source_file or normalize_heading(record.get("source_heading",""))!=normalize_heading(source_page.get("source_heading","")):
        raise ValueError(f"Issue {issue} page {ref}: existing checkpoint source mapping mismatch")
    translation=record.get("translation","")
    source_paragraphs=source_page.get("paragraphs",[])
    if not isinstance(translation,str) or (source_paragraphs and not translation.strip()):
        raise ValueError(f"Issue {issue} page {ref}: existing text checkpoint is empty or invalid")
    paragraph_types=source_page.get("paragraph_types")
    if paragraph_types is not None:
        blocks=record.get("blocks")
        if not isinstance(blocks,list) or len(blocks)!=len(source_paragraphs) or len(paragraph_types)!=len(source_paragraphs) or any(
            not isinstance(block,dict) or block.get("type")!=kind or
            not isinstance(block.get("translation",block.get("text")),str) or not block.get("translation",block.get("text")).strip()
            for kind,block in zip(paragraph_types,blocks,strict=True)
        ):
            raise ValueError(f"Issue {issue} page {ref}: existing indexed paragraph checkpoint is incomplete")
        translated_count=len(blocks)
    else:
        legacy_footer_split=_legacy_footer_split(record,source_page)
        translated_paragraphs=[part for part in translation.split("\n\n") if part.strip()]
        translated_count=len(source_paragraphs) if legacy_footer_split is not None else len(translated_paragraphs)
        if legacy_footer_split is None and translated_count!=len(source_paragraphs) and not (
            allow_prefix_repair and 0<translated_count<len(source_paragraphs)
        ):
            raise ValueError(f"Issue {issue} page {ref}: existing paragraph checkpoint count mismatch")
    source_captions=source_page.get("captions",[])
    captions=record.get("captions",[])
    if not isinstance(captions,list):
        raise ValueError(f"Issue {issue} page {ref}: existing caption checkpoint is invalid")
    if len(captions)!=len(source_captions) or any(
        not isinstance(value,str) or (source.strip() and not value.strip()) or
        (not source.strip() and value.strip())
        for source,value in zip(source_captions,captions,strict=True)
    ):
        raise ValueError(f"Issue {issue} page {ref}: existing caption checkpoint is incomplete")
    types=source_page.get("paragraph_types")
    if types is not None and "h2" in types:
        blocks=record.get("blocks")
        if not isinstance(blocks,list) or len(blocks)!=len(types) or any(
            not isinstance(block,dict) or block.get("type")!=kind
            for kind,block in zip(types,blocks,strict=True)
        ):
            raise ValueError(f"Issue {issue} page {ref}: existing indexed heading block mapping is incomplete")
    return translated_count

def _footer_translations_complete(record:dict,source_page:dict)->bool:
    source=source_page.get("footers",[])
    if not isinstance(source,list): raise ValueError("Source footer blocks must be an array")
    existing=record.get("footers")
    if not source:
        if existing not in (None,[]): raise ValueError("Unexpected footer translations in existing checkpoint")
        return True
    if existing is None or existing==[]: return False
    if not isinstance(existing,list) or len(existing)!=len(source):
        raise ValueError(f"Issue page {source_page.get('page')}: existing footer checkpoint has an invalid structure")
    if any(not isinstance(value,str) or (original.strip() and not value.strip()) or
           (not original.strip() and value.strip())
           for original,value in zip(source,existing,strict=True)):
        raise ValueError(f"Issue page {source_page.get('page')}: existing footer checkpoint is incomplete")
    return True


def _load_extracted(root:Path,issue:int):
    config=_assignment(root/"issues"/str(issue)/"reading.js","CINEFEX_READING")
    extracted=extract_issue_indexed_sources(root,issue) if 11<=issue<=40 else extract_issue_native_sources(root,issue)
    metadata={str(item.get("id")):item for item in config.get("articles",[])}
    articles=[]; seen=set()
    for item in extracted:
        article_id=str(item["article_id"]); source_meta=metadata.get(article_id)
        if source_meta is None: raise ValueError(f"Issue {issue}: extracted article {article_id} is absent from reading.js")
        position=list(metadata).index(article_id)
        pages=[{**page,"page":issue_page_ref(list(metadata.values()),position,str(page["page"]))} for page in item["pages"]]
        for page in pages:
            ref=canonical_page_ref(page["page"])
            if ref in seen: raise ValueError(f"Issue {issue}: duplicate source page {ref} across articles")
            seen.add(ref)
        articles.append({"article":{"id":article_id,"title":source_meta.get("title",""),"title_it":source_meta.get("title_it"),"author":source_meta.get("author","")},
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
    home=matches[0].get("stories") if len(matches)==1 else None
    # The home can write a title in another way (without the subtitle, for example): both forms are translated.
    if not isinstance(home,list) or len(home)!=len(titles) or any(not isinstance(value,str) for value in home):
        raise ValueError(f"Issue {issue}: home and sidebar source story inventories differ")
    existing_sidebar=[s.get("title_it") for s in stories]
    existing_home=matches[0].get("stories_it")
    if not titles: return titles,None
    sources=story_title_sources(titles,home)
    if all(value is None for value in existing_sidebar) and existing_home is None: return sources,None
    if isinstance(existing_home,list) and len(existing_home)==len(home):
        existing=existing_sidebar+[value for value,title,other in zip(existing_home,home,titles,strict=True) if title!=other]
        if all(isinstance(value,str) and value.strip() for value in existing) and split_story_titles(titles,home,existing)[1]==existing_home:
            return sources,existing
    raise ValueError(f"Issue {issue}: partial or inconsistent existing story title translations")

def _metadata_changes(root:Path,issue:int,titles:list[str],article_titles:list[str],*,allow_existing_overwrite:bool=False)->dict[str,bytes]:
    if not titles and not article_titles: return {}
    with tempfile.TemporaryDirectory(prefix="cinefex-metadata-") as directory:
        tmp=Path(directory); issue_copy=tmp/"data.js"; catalog_copy=tmp/"catalog.js"; reading_copy=tmp/"reading.js"; index_copy=tmp/"index.html"
        issue_copy.write_bytes((root/"issues"/str(issue)/"data.js").read_bytes())
        catalog_copy.write_bytes((root/"assets/data/catalog.js").read_bytes())
        reading_copy.write_bytes((root/"issues"/str(issue)/"reading.js").read_bytes())
        index_copy.write_bytes((root/"issues"/str(issue)/"index.html").read_bytes())
        if titles: apply_story_title_translations(issue_copy,catalog_copy,issue,titles,allow_existing_overwrite=allow_existing_overwrite)
        if article_titles: apply_article_title_translations(reading_copy,issue,article_titles,allow_existing_overwrite=allow_existing_overwrite)
        from translation_metadata import apply_reader_localization_scripts
        apply_reader_localization_scripts(index_copy)
        return {f"issues/{issue}/data.js":issue_copy.read_bytes(),
                "assets/data/catalog.js":catalog_copy.read_bytes(),
                f"issues/{issue}/reading.js":reading_copy.read_bytes(),
                f"issues/{issue}/index.html":index_copy.read_bytes()}

def _localized_index(root:Path,issue:int)->dict[str,bytes]:
    """The page of the issue with the localization scripts, when it does not load them yet."""
    from translation_metadata import apply_reader_localization_scripts
    index=root/"issues"/str(issue)/"index.html"
    with tempfile.TemporaryDirectory(prefix="cinefex-index-") as directory:
        copy=Path(directory)/"index.html"; copy.write_bytes(index.read_bytes()); apply_reader_localization_scripts(copy)
        return {f"issues/{issue}/index.html":copy.read_bytes()} if copy.read_bytes()!=index.read_bytes() else {}

def build_issue_changes(root:Path,issue:int,articles:list[dict],new_records:list[dict],titles:list[str]|None,article_titles:list[str],related_titles:dict[str,str]|None=None,page_updates:dict[str,dict]|None=None,*,allow_existing_overwrite:bool=False,allow_verified_review:bool=False,pending:dict[str,int]|None=None,reviewed_pages:dict[str,str]|None=None,pending_titles:int=0)->dict[str,bytes]:
    expected={canonical_page_ref(page["page"]) for item in articles for page in item["pages"]}
    if not expected: raise ValueError(f"Issue {issue}: no translatable source pages")
    existing_dir=root/"content/it/issues"/str(issue)/"pages"
    existing_ids=set()
    if existing_dir.exists():
        for path in existing_dir.glob("*.json"):
            if path.is_file(): existing_ids.add(page_from_filename(path.stem))
    if not existing_ids<=expected:
        raise ValueError(f"Issue {issue}: existing page records outside authorized source coverage: {sorted(existing_ids-expected,key=page_sort_key)}")
    new_ids=[canonical_page_ref(record["page"]) for record in new_records]
    if len(new_ids)!=len(set(new_ids)) or set(new_ids)&existing_ids:
        raise ValueError(f"Issue {issue}: new page records collide with existing checkpoints")
    pending=pending or {}
    if existing_ids|set(new_ids)|set(pending)!=expected:
        missing=sorted(expected-(existing_ids|set(new_ids)|set(pending)),key=page_sort_key)
        raise ValueError(f"Issue {issue}: incomplete page coverage: {missing}")
    changes={}
    page_updates=page_updates or {}
    if not set(page_updates)<=existing_ids:
        raise ValueError(f"Issue {issue}: page repairs must target existing checkpoints only")
    for page_id,record in page_updates.items():
        page_path=f"content/it/issues/{issue}/pages/{page_filename(page_id)}.json"
        changes[page_path]=(json.dumps(record,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    for record in new_records:
        page_path=f"content/it/issues/{issue}/pages/{page_filename(record['page'])}.json"
        changes[page_path]=(json.dumps(record,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    if pending_titles: changes.update(_localized_index(root,issue)) # The titles stay as they are until all of them are in Italian.
    else:
        source_story_titles,_=_story_sources(root,issue)
        if len(titles)!=len(source_story_titles) or any(not isinstance(value,str) or not value.strip() for value in titles):
            raise ValueError(f"Issue {issue}: sidebar story title translations are incomplete")
        changes.update(_metadata_changes(root,issue,titles,article_titles,allow_existing_overwrite=allow_existing_overwrite))
        index_payload=changes.get(f"issues/{issue}/index.html",b"")
        localization_position=index_payload.find(b"issue-localization.js")
        reader_position=index_payload.find(b"reader.js")
        i18n_position=index_payload.find(b"assets/js/i18n.js")
        if not (0 <= localization_position < reader_position < i18n_position):
            raise ValueError(f"Issue {issue}: Reader localization scripts are missing, duplicated or out of order")
        changes.update(build_related_changes(root,related_titles or {},issue=issue,allow_existing_overwrite=allow_existing_overwrite))
    manifest_path=root/"content/it/manifest.json"; manifest=load_json(manifest_path)
    entry=manifest.get("issues",{}).get(str(issue))
    if not isinstance(entry,dict) or (entry.get("verified") is not False and not (allow_verified_review and entry.get("verified") is True)):
        raise ValueError(f"Issue {issue}: manifest is not eligible for translation production/review")
    content_changed=bool(new_ids) or any(path!="scripts/indexing/data/franchise-translations-it.json" and (not (root/path).is_file() or (root/path).read_bytes()!=payload) for path,payload in changes.items())
    entry["translated_pages"]=sorted(existing_ids|set(new_ids),key=page_sort_key)
    entry["translation_complete"]=not pending and not pending_titles
    entry.pop("reviewed_pages",None) # Needed only while the issue is incomplete.
    entry.pop("pending_pages",None); entry.pop("pending_titles",None)
    if pending_titles: entry["pending_titles"]=pending_titles
    if pending: entry["pending_pages"]={page:pending[page] for page in sorted(pending,key=page_sort_key)}
    if pending or pending_titles:
        entry["reviewed_pages"]={page:(reviewed_pages or {})[page] for page in sorted(reviewed_pages or {},key=page_sort_key)}
        entry.pop("editorial_review_complete",None)
    else: entry["editorial_review_complete"]=True
    if entry.get("verified") is True and content_changed:
        entry["verified"]=False
        entry["status"]="in_progress"
    elif entry.get("verified") is not True:
        entry["verified"]=False
        entry["status"]="in_progress"
    manifest["completed_issues"]=sum(1 for value in manifest["issues"].values() if value.get("verified") is True)
    changes["content/it/manifest.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    return changes

def apply_issue_changes(root:Path,changes:dict[str,bytes],*,allow_existing_page_updates:set[str]|None=None)->list[str]:
    created=[]; backups={}; allowed={canonical_page_ref(value) for value in (allow_existing_page_updates or set())}
    try:
        for relative,payload in changes.items():
            path=root/relative
            if path.exists():
                if relative.startswith("content/it/issues/") and relative.endswith(".json"):
                    page_id=page_from_filename(Path(relative).stem)
                    if page_id not in allowed:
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

MAX_TRANSLATION_UNIT_CHARACTERS=3500
MAX_REVIEW_BATCH_CHARACTERS=10000


def _group_translation_indices(values:list[str],max_characters:int=MAX_TRANSLATION_UNIT_CHARACTERS)->list[list[int]]:
    groups=[]; current=[]; size=0
    for index,value in enumerate(values):
        if current and size+len(value)>max_characters:
            groups.append(current); current=[]; size=0
        current.append(index); size+=len(value)
    if current: groups.append(current)
    return groups


MAX_TRANSLATION_UNIT_CHARACTERS=3500
MAX_REVIEW_BATCH_CHARACTERS=10000
MAX_SINGLE_TEXT_SEGMENT_CHARACTERS=1200


def _group_translation_indices(values:list[str],max_characters:int=MAX_TRANSLATION_UNIT_CHARACTERS)->list[list[int]]:
    groups=[]; current=[]; size=0
    for index,value in enumerate(values):
        if current and size+len(value)>max_characters:
            groups.append(current); current=[]; size=0
        current.append(index); size+=len(value)
    if current: groups.append(current)
    return groups


def _split_text_for_output_budget(value:str,max_characters:int=MAX_SINGLE_TEXT_SEGMENT_CHARACTERS)->list[str]:
    """Split an oversized single block at sentence/word boundaries for safe model output."""
    if len(value)<=max_characters: return []
    sentences=re.split(r"(?<=[.!?])\s+",value.strip())
    pieces=[]
    for sentence in sentences:
        if len(sentence)<=max_characters:
            pieces.append(sentence)
            continue
        words=sentence.split()
        current=""
        for word in words:
            if current and len(current)+1+len(word)>max_characters:
                pieces.append(current); current=word
            else:
                current=(current+" "+word).strip()
        if current: pieces.append(current)
    segments=[]; current=""
    for piece in pieces:
        if current and len(current)+1+len(piece)>max_characters:
            segments.append(current); current=""
        current=(current+" "+piece).strip()
    if current: segments.append(current)
    if len(segments)<=1:
        return [value[index:index+max_characters] for index in range(0,len(value),max_characters)]
    return segments


def _rejoin_lines(response:str,unit:dict)->str|None:
    """A block of several lines (credits, names) returned as one element per line is put together again."""
    try: payload=json.loads(response.strip())
    except json.JSONDecodeError: return None
    pages=payload.get("pages") if isinstance(payload,dict) else None
    if not isinstance(pages,list) or len(pages)!=1 or not isinstance(pages[0],dict): return None
    fields=[field for field in ("paragraphs","captions","footers") if unit.get(field)]
    if len(fields)!=1 or len(unit[fields[0]])!=1: return None
    lines=pages[0].get(fields[0]); expected=[line for line in unit[fields[0]][0].splitlines() if line.strip()]
    if not isinstance(lines,list) or len(lines)<2 or len(lines)!=len(expected): return None
    if any(not isinstance(line,str) or not line.strip() for line in lines): return None
    pages[0][fields[0]]=["\n".join(line.strip() for line in lines)]
    return json.dumps(payload,ensure_ascii=False)


def _translate_page_units(issue:int,article:dict,page:dict,translator:Callable[[str],str],*,
                         progress:Callable[[dict],None]|None=None,resume:dict|None=None,
                         context:dict|None=None,previous:str="")->dict:
    """Translate bounded editorial groups and persist each completed group when requested."""
    page_id=str(page["page"])
    paragraphs=page.get("paragraphs",[])
    captions=page.get("captions",[])
    footers=page.get("footers",[])
    initial=resume or {}
    result=initial.get("result") if isinstance(initial.get("result"),dict) else None
    if result is None:
        result={"page":page_id,"heading":"","paragraphs":[""]*len(paragraphs),
                "captions":[""]*len(captions),"footers":[""]*len(footers)}
    if (str(result.get("page"))!=page_id or
        any(not isinstance(result.get(field),list) or len(result[field])!=len(values)
            for field,values in (("paragraphs",paragraphs),("captions",captions),("footers",footers)))):
        raise ValueError(f"Issue {issue} page {page_id}: partial translation checkpoint structure mismatch")
    done={}
    saved_done=initial.get("done",{}) if isinstance(initial.get("done"),dict) else {}
    for field,values in (("paragraphs",paragraphs),("captions",captions),("footers",footers)):
        indices=saved_done.get(field,[])
        if not isinstance(indices,list) or any(not isinstance(index,int) or index<0 or index>=len(values) for index in indices):
            raise ValueError(f"Issue {issue} page {page_id}: partial translation checkpoint indices are invalid")
        done[field]=set(indices)
    heading_done=bool(initial.get("heading_done",not bool(page.get("source_heading","").strip())))
    heading_pending=bool(page.get("source_heading","").strip()) and not heading_done

    # Answers already received for the parts of a group that had to be divided.
    pieces=dict(initial["pieces"]) if isinstance(initial.get("pieces"),dict) else {}
    divided=set(initial["divided"]) if isinstance(initial.get("divided"),list) else set()

    def save_progress():
        if progress is not None:
            progress({"result":result,"done":{field:sorted(indices) for field,indices in done.items()},
                      "heading_done":heading_done,"pieces":pieces,"divided":sorted(divided)})

    def piece_id(unit:dict)->str:
        return hashlib.sha256(json.dumps(unit,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()

    def translate_piece(unit:dict)->dict:
        key=piece_id(unit)
        if key not in pieces:
            answer=translate(unit); pieces[key]=answer; save_progress()
        return pieces[key]

    def divisible(unit:dict)->bool:
        values=[value for field in ("paragraphs","captions","footers") for value in unit.get(field,[])]
        return len(values)>1 or len(_split_text_for_output_budget(values[0] if values else unit.get("source_heading","")))>1

    def split_unit(unit:dict)->dict:
        # Decided before saving that the unit is divided: otherwise every later run would stop here without asking again.
        if not divisible(unit): raise ValueError(f"Issue {issue} page {page_id}: output limit reached for an indivisible editorial block")
        if piece_id(unit) not in divided: divided.add(piece_id(unit)); save_progress()
        for field in ("paragraphs","captions","footers"):
            values=unit.get(field,[])
            if len(values)>1:
                middle=len(values)//2
                left={"page":page_id,"source_heading":unit.get("source_heading",""),
                      "paragraphs":[],"captions":[],"footers":[]}
                right={"page":page_id,"source_heading":"","paragraphs":[],"captions":[],"footers":[]}
                left[field]=values[:middle]; right[field]=values[middle:]
                if field=="paragraphs" and "paragraph_types" in unit:
                    left["paragraph_types"]=unit["paragraph_types"][:middle]
                    right["paragraph_types"]=unit["paragraph_types"][middle:]
                first=translate_piece(left); second=translate_piece(right)
                return {"page":page_id,"heading":first["heading"] or second["heading"],
                        "paragraphs":first["paragraphs"]+second["paragraphs"],
                        "captions":first["captions"]+second["captions"],
                        "footers":first["footers"]+second["footers"]}
            if len(values)==1:
                segments=_split_text_for_output_budget(values[0])
                if len(segments)>1:
                    translated_segments=[]; heading=""
                    for index,segment in enumerate(segments):
                        child={"page":page_id,"source_heading":unit.get("source_heading","") if index==0 else "",
                               "paragraphs":[],"captions":[],"footers":[]}
                        child[field]=[segment]
                        if field=="paragraphs" and "paragraph_types" in unit:
                            child["paragraph_types"]=[unit["paragraph_types"][0]]
                        translated=translate_piece(child)
                        translated_segments.append(translated[field][0])
                        if index==0: heading=translated["heading"]
                    return {"page":page_id,"heading":heading,"paragraphs":
                            [" ".join(translated_segments)] if field=="paragraphs" else [],
                            "captions":[" ".join(translated_segments)] if field=="captions" else [],
                            "footers":[" ".join(translated_segments)] if field=="footers" else []}
        heading=unit.get("source_heading","")
        segments=_split_text_for_output_budget(heading)
        if len(segments)>1:
            translated=[]
            for segment in segments:
                child={"page":page_id,"source_heading":segment,"paragraphs":[],"captions":[],"footers":[]}
                translated.append(translate_piece(child)["heading"])
            return {"page":page_id,"heading":" ".join(translated),"paragraphs":[],"captions":[],"footers":[]}
        raise ValueError(f"Issue {issue} page {page_id}: output limit reached for an indivisible editorial block")

    official_titles=(context or {}).get("official_titles",[])

    def accept(response:str,unit:dict)->dict:
        translated=parse_translation_response(response,[unit])[0]
        translated["heading"]=official(unit.get("source_heading","")) or translated["heading"]
        english=[f"{field} {index+1}" for field in ("paragraphs","captions","footers")
                 for index,(source,value) in enumerate(zip(unit.get(field,[]),translated[field],strict=True)) if is_untranslated(source,value)]
        if english: raise ValueError("testo rimasto in inglese, da tradurre in italiano: "+", ".join(english))
        return translated

    def doubts_about(unit:dict,translated:dict)->str:
        problem=title_problem(unit.get("source_heading",""),translated["heading"]) if unit.get("source_heading","").strip() else None
        doubts=[f"heading: {problem}"] if problem else []
        left=sorted({item for field in ("paragraphs","captions","footers") for source,value in zip(unit.get(field,[]),translated[field],strict=True)
                     for item in left_in_english(source,value,official_titles)})
        if left: doubts.append("opere da citare con il titolo italiano ufficiale: "+"; ".join(left))
        terms=term_problems(unit,translated)
        if terms: doubts.append("termini tecnici da lasciare in inglese, mai tradotti: "+"; ".join(name for name,_ in terms))
        return ". ".join(doubts)

    def with_italian_heading(translated:dict,unit:dict)->dict:
        """A title still in English is asked alone, saying what is wrong; it is never accepted."""
        source=unit.get("source_heading","")
        if not source.strip(): return translated
        for _ in range(MAX_TITLE_REQUESTS):
            problem=title_problem(source,translated["heading"])
            if problem is None: return translated
            alone={"page":page_id,"source_heading":source,"paragraphs":[],"captions":[],"footers":[]}
            prompt=build_translation_prompt(issue,article,[alone]).replace("MATERIALE SORGENTE JSON:\n",
                f"Traduci soltanto heading, che è un titolo. La versione «{translated['heading']}» è stata rifiutata: {problem}.\n\nMATERIALE SORGENTE JSON:\n",1)
            try: translated={**translated,"heading":accept(translator(prompt),alone)["heading"]}
            except ValueError: continue
        if title_problem(source,translated["heading"]) is not None: raise ValueError(f"Issue {issue} page {page_id}: the heading is not in Italian")
        return translated

    def translate(unit:dict)->dict:
        # The group was already divided by an earlier run: continue with its parts instead of asking for the whole again.
        if piece_id(unit) in divided: return split_unit(unit)
        prompt=build_translation_prompt(issue,article,[unit])
        if len(prompt)>MAX_TRANSLATION_PROMPT_CHARACTERS:
            raise ValueError(f"Issue {issue} page {page_id}: one editorial unit exceeds the prompt safety limit")
        before=[value for value in result["paragraphs"] if value.strip()]
        prompt=with_context(prompt,context,before[-1] if before else previous)
        try:
            response=translator(prompt)
        except RuntimeError as exc:
            if "max_completion_tokens" in str(exc):
                return split_unit(unit)
            raise
        first=None
        try:
            first=accept(response,unit)
            doubts=doubts_about(unit,first)
            if doubts: raise ValueError(doubts)
            return first
        except ValueError as first_error:
            repair_instruction=(
                "La risposta precedente è stata rifiutata perché non rispettava esattamente lo schema richiesto: "
                +str(first_error)+". Ripeti la traduzione dello stesso materiale. Elementi richiesti: "
                +", ".join(f"{field} {len(unit.get(field,[]))}" for field in ("paragraphs","captions","footers"))
                +". Un elemento che contiene più righe resta un solo elemento, con gli stessi a capo. Restituisci esclusivamente un oggetto "
                "JSON con la sola chiave pages e tutti i campi obbligatori; nessun campo aggiuntivo, commento o Markdown."
            )
            source_marker="MATERIALE SORGENTE JSON:\n"
            repair_prompt=(prompt.replace(source_marker,repair_instruction+"\n\n"+source_marker,1)
                           if source_marker in prompt else prompt+"\n\n"+repair_instruction)
            try:
                repaired=translator(repair_prompt)
            except RuntimeError as exc:
                if "max_completion_tokens" in str(exc):
                    return split_unit(unit)
                raise
            try:
                return with_italian_heading(accept(repaired,unit),unit)
            except ValueError as second_error:
                if first is not None: return with_italian_heading(first,unit) # Only titles or terms were in doubt.
                joined=_rejoin_lines(repaired,unit)
                if joined is not None:
                    try: return accept(joined,unit)
                    except ValueError: pass
                # Smaller requests leave less room for a wrong structure.
                values=[value for field in ("paragraphs","captions","footers") for value in unit.get(field,[])]
                if values and divisible(unit): return split_unit(unit)
                raise ValueError(
                    f"Issue {issue} page {page_id}: malformed unit response after one strict-format repair: {second_error}"
                ) from second_error

    for field,values in (("paragraphs",paragraphs),("captions",captions),("footers",footers)):
        pending=[index for index in range(len(values)) if index not in done[field]]
        pending_values=[values[index] for index in pending]
        for local_indices in _group_translation_indices(pending_values):
            indices=[pending[index] for index in local_indices]
            source_values=[values[index] for index in indices]
            if not any(value.strip() for value in source_values):
                done[field].update(indices); save_progress(); continue
            unit={"page":page_id,"source_heading":page.get("source_heading","") if heading_pending else "",
                  "paragraphs":[],"captions":[],"footers":[]}
            unit[field]=source_values
            if field=="paragraphs" and page.get("paragraph_types") is not None:
                unit["paragraph_types"]=[page["paragraph_types"][index] for index in indices]
            translated=translate(unit)
            if heading_pending:
                result["heading"]=translated["heading"]; heading_pending=False; heading_done=True
            # An empty line separates paragraphs in the record: inside one block it would count as another paragraph.
            for index,value in zip(indices,translated[field],strict=True): result[field][index]=re.sub(r"\n\s*\n","\n",value)
            pieces.clear(); divided.clear()
            done[field].update(indices); save_progress()

    if heading_pending:
        unit={"page":page_id,"source_heading":page["source_heading"],"paragraphs":[],"captions":[],"footers":[]}
        result["heading"]=translate(unit)["heading"]
        heading_pending=False; heading_done=True; pieces.clear(); divided.clear(); save_progress()
    return result

def _chunk_review_entries(entries:list[tuple[dict,dict]],max_characters:int=MAX_REVIEW_BATCH_CHARACTERS)->list[list[tuple[dict,dict]]]:
    batches=[]; current=[]; size=0
    for entry in entries:
        source_size=len(json.dumps(entry[0],ensure_ascii=False))
        candidate_size=len(json.dumps(entry[1],ensure_ascii=False))
        entry_size=source_size+candidate_size
        if current and size+entry_size>max_characters:
            batches.append(current); current=[]; size=0
        current.append(entry); size+=entry_size
    if current: batches.append(current)
    return batches


MAX_TITLE_REQUESTS=3


def _heading_in_english(source_page:dict,record:dict)->bool:
    source=source_page.get("source_heading","") or ""
    return bool(source.strip()) and title_problem(source,record.get("heading") or "") is not None


MAX_SINGLE_REVIEW_CHARACTERS=20000
# Decision of the user (RL-13): after these attempts, one per run, a page is set aside and the next issue can start. With
# more such pages than this the agent insists, until the general rule below applies.
MAX_PAGE_ATTEMPTS=5
MAX_PENDING_PAGES=3
MAX_FAILURES_IN_A_ROW=3
# Pages that had already failed do not count among those: they wait together at the end, and trying only three of them in each run
# would keep an issue with many of them open for a week.
MAX_RETRIES_PER_RUN=10
# The general rule: an issue that does not advance by a single page in this many runs, whatever the reason, leaves its place to
# the next one. No list of known faults has to be complete. Quota, network and availability are not counted: they end by themselves.
MAX_RUNS_WITHOUT_PROGRESS=12
MAX_TITLE_ATTEMPTS=5
MAX_BRIEF_ATTEMPTS=3
REVIEW_PART_CHARACTERS=9000


def _review_parts(source_page:dict,record:dict,max_characters:int)->list[dict]:
    """Divide a page between whole blocks. Each part has its source, its candidate and the positions of its blocks."""
    paragraphs=_record_paragraphs(record,source_page)
    fields={"paragraphs":(source_page.get("paragraphs",[]),paragraphs),"captions":(source_page.get("captions",[]),record.get("captions") or []),
            "footers":(source_page.get("footers",[]),record.get("footers") or [])}
    parts=[]; current=None; size=0
    for field,(sources,values) in fields.items():
        if len(sources)!=len(values): raise ValueError(f"Page {source_page.get('page')}: blocks to review do not match the source")
        for index,(original,value) in enumerate(zip(sources,values,strict=True)):
            if current is None or size and size+len(value)>max_characters:
                current={"source":{"paragraphs":[],"captions":[],"footers":[]},"candidate":{"paragraphs":[],"captions":[],"footers":[]},"indices":[]}
                parts.append(current); size=0
            current["source"][field].append(original); current["candidate"][field].append(value); current["indices"].append((field,index)); size+=len(value)
    if record.get("heading"):
        if not parts: parts.append({"source":{"paragraphs":[],"captions":[],"footers":[]},"candidate":{"paragraphs":[],"captions":[],"footers":[]},"indices":[]})
        parts[0]["source"]["heading"]=source_page.get("source_heading",""); parts[0]["candidate"]["heading"]=record["heading"]
    return parts


def _record_paragraphs(record:dict,source_page:dict)->list[str]:
    if source_page.get("paragraph_types") is not None:
        return [block.get("translation",block.get("text")) for block in record.get("blocks",[])]
    return record["translation"].split("\n\n") if record.get("translation") else []


def _record_term_problems(source_page:dict,record:dict)->list[tuple[str,str]]:
    return term_problems(source_page,{**record,"paragraphs":_record_paragraphs(record,source_page)})


def _review_in_parts(article:dict,source_page:dict,record:dict,reviewer_call:Callable[[str],str],corrector_call:Callable[[str],str]|None,
                     context:dict|None,resume:dict|None,save:Callable[[dict],None]|None,max_characters:int)->dict:
    """The same two reviews, on parts of a page whose correction would not fit in one answer."""
    from translation_self_review import iteratively_self_review
    parts=_review_parts(source_page,record,max_characters); states=dict((resume or {}).get("parts") or {}); values={}
    for number,part in enumerate(parts):
        source=json.dumps({"article":article,"page":str(source_page["page"]),"part":f"{number+1}/{len(parts)}",**part["source"]},ensure_ascii=False)
        if context: source=NOTE+json.dumps(context,ensure_ascii=False)+"\n\nFONTE DELLA PARTE DI PAGINA:\n"+source
        candidate=json.dumps(part["candidate"],ensure_ascii=False); state=states.get(str(number))
        key=hashlib.sha256((source+candidate).encode("utf-8")).hexdigest()
        if isinstance(state,dict) and state.get("reviewed_key")==key: reviewed=state["reviewed"]
        else:
            def keep(value,number=number):
                states[str(number)]=value
                if save is not None: save({"parts":states})
            reviewed=json.loads(iteratively_self_review(source,candidate,reviewer_call,corrector_call,state,keep))
            keep({"reviewed_key":key,"reviewed":reviewed})
        counters={"paragraphs":0,"captions":0,"footers":0}
        for field,index in part["indices"]:
            value=reviewed[field][counters[field]]; counters[field]+=1
            values[(field,index)]=re.sub(r"\n\s*\n","\n",value)
        if "heading" in reviewed: values["heading"]=reviewed["heading"]
    result=dict(record); paragraphs=[values[("paragraphs",index)] for index in range(len(source_page.get("paragraphs",[])))]
    if paragraphs: result["translation"]="\n\n".join(paragraphs)
    if source_page.get("paragraph_types") is not None:
        result["blocks"]=[{**block,("translation" if "translation" in block else "text"):value} for block,value in zip(record["blocks"],paragraphs,strict=True)]
    if record.get("captions"): result["captions"]=[values[("captions",index)] for index in range(len(record["captions"]))]
    if record.get("footers"): result["footers"]=[values[("footers",index)] for index in range(len(record["footers"]))]
    if "heading" in values: result["heading"]=values["heading"]
    return result


def _review_page_batch(article:dict,entries:list[tuple[dict,dict]],reviewer_call:Callable[[str],str],
                       corrector_call:Callable[[str],str]|None=None,context:dict|None=None,
                       resume:dict|None=None,save:Callable[[dict],None]|None=None,failures:int=0)->list[dict]:
    """Run the two independent editorial passes over a bounded batch of complete pages.

    A page too long for one answer, or that has already failed more than once as a whole, is reviewed in parts."""
    from translation_self_review import iteratively_self_review
    source_context=json.dumps({"article":article,"pages":[source for source,_ in entries]},ensure_ascii=False)
    if context: source_context=NOTE+json.dumps(context,ensure_ascii=False)+"\n\nFONTE DELLE PAGINE:\n"+source_context
    candidate=json.dumps([record for _,record in entries],ensure_ascii=False)
    def in_parts(): return [_review_in_parts(article,*entries[0],reviewer_call,corrector_call,context,resume,save,REVIEW_PART_CHARACTERS//(2 if failures>=4 else 1))]
    if len(entries)==1 and (len(candidate)>MAX_SINGLE_REVIEW_CHARACTERS or failures>=2 or isinstance((resume or {}).get("parts"),dict)): return in_parts()
    try:
        reviewed=iteratively_self_review(source_context,candidate,reviewer_call,corrector_call,resume,save)
    except RuntimeError as exc:
        if "max_completion_tokens" in str(exc):
            if len(entries)==1: return in_parts()
            middle=len(entries)//2
            return (_review_page_batch(article,entries[:middle],reviewer_call,corrector_call,context)
                    +_review_page_batch(article,entries[middle:],reviewer_call,corrector_call,context))
        raise
    result=json.loads(reviewed)
    if not isinstance(result,list) or len(result)!=len(entries) or any(not isinstance(item,dict) for item in result):
        raise ValueError("Editorial batch review returned an invalid page-record list")
    return result


def _load_page_checkpoint(path:Path|None,issue:int,page_id:str,source_page:dict,source_file:str)->dict|None:
    """A checkpoint that no longer matches its source, or is still in English, is not used: that page alone is done again."""
    if path is None or not path.is_file(): return None
    try: payload=load_json(path)
    except ValueError: return None
    fingerprint=hashlib.sha256(json.dumps(source_page,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()
    if (not isinstance(payload,dict) or payload.get("issue")!=issue or
        str(payload.get("page"))!=str(page_id) or payload.get("source_fingerprint")!=fingerprint or
        payload.get("stage") not in ("translated","reviewed") or not isinstance(payload.get("record"),dict)): return None
    try: _validate_existing_record(payload["record"],issue,source_file,source_page,allow_prefix_repair=(issue,str(page_id)) in PREFIX_REPAIR_ALLOWLIST)
    except ValueError: return None
    return None if untranslated_blocks(source_page,payload["record"]) or _heading_in_english(source_page,payload["record"]) else payload


def _certificate(source_page:dict,record:dict)->str:
    """Identifies a page that passed both reviews: it is valid only for exactly this source and this translation."""
    return hashlib.sha256(json.dumps([source_page,record],ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()


def publish_reviewed_pages(root:Path,checkpoint_root:Path)->dict:
    """Write the pages of the current issue that have passed both editorial reviews, before the issue is complete.

    No model is called. The issue stays incomplete: metadata and the final checks still belong to execute_issue."""
    report=audit(root); issue=report.get("candidate_issue")
    result={"candidate_issue":issue,"published_pages":0,"model_invoked":False,"writes_performed":False}
    manifest_path=root/"content/it/manifest.json"; manifest=load_json(manifest_path)
    entry=manifest["issues"].get(str(issue)) if issue is not None else None
    # Issues 1 and 2 are already complete: their second review is published only as a whole.
    if report.get("source_coverage_blocked") or not isinstance(entry,dict) or entry.get("verified") is not False or entry.get("translation_complete") is True: return result
    changes={}; updated=set(); available=[]; total=0; certified=dict(entry.get("reviewed_pages",{}))
    for item in _load_extracted(root,issue):
        for source_page in item["pages"]:
            total+=1; page_id=canonical_page_ref(source_page["page"]); path=_record_path(root,issue,page_id)
            saved=_load_page_checkpoint(checkpoint_root/f"issue-{issue}"/"pages"/f"{page_filename(page_id)}.json",issue,page_id,source_page,item["source_file"])
            if saved and saved["stage"]=="reviewed" and _footer_translations_complete(saved["record"],source_page):
                payload=(json.dumps(saved["record"],ensure_ascii=False,indent=2)+"\n").encode("utf-8")
                if not path.is_file() or path.read_bytes()!=payload:
                    changes[f"content/it/issues/{issue}/pages/{page_filename(page_id)}.json"]=payload
                    if path.is_file(): updated.add(page_id)
                available.append(page_id)
                if saved.get("context"): certified[page_id]=_certificate(source_page,saved["record"])
            elif path.is_file(): available.append(page_id)
    result.update({"available_pages":len(available),"source_pages":total})
    if not changes and certified==entry.get("reviewed_pages",{}): return result
    result["published_pages"]=len(changes)
    changes.update(_localized_index(root,issue))
    entry["translated_pages"]=sorted(available,key=page_sort_key); entry["status"]="in_progress"
    if certified: entry["reviewed_pages"]={key:certified[key] for key in sorted(certified,key=page_sort_key)}
    changes["content/it/manifest.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    apply_issue_changes(root,changes,allow_existing_page_updates=updated)
    result["writes_performed"]=True
    return result


class ArticleNotRead(Exception):
    """The preliminary reading of an article had no usable answer."""


def about_the_text(error:Exception)->bool:
    """True when only that text has to wait. Quota, network and availability, the other errors of the client, concern every request."""
    return isinstance(error,EditorialReviewError) or getattr(error,"content_related",False) or not isinstance(error,RuntimeError)


def _reviewed_pages(issue:int,entry:dict,checkpoint_root:Path)->int:
    done=set(entry.get("reviewed_pages",{}))
    for path in (checkpoint_root/f"issue-{issue}"/"pages").glob("*.json"):
        try: saved=load_json(path)
        except ValueError: continue
        if isinstance(saved,dict) and saved.get("stage")=="reviewed": done.add(str(saved.get("page")))
    return len(done)


def count_run_without_progress(root:Path,checkpoint_root:Path)->int:
    """Runs in a row in which the current issue has not advanced, this one included."""
    manifest=load_json(root/"content/it/manifest.json"); issue=select_next_issue(manifest)
    if issue is None or issue in (1,2): return 0
    path=checkpoint_root/f"issue-{issue}"/"progress.json"; reviewed=_reviewed_pages(issue,manifest["issues"][str(issue)],checkpoint_root)
    try: saved=load_json(path)
    except ValueError: saved={}
    runs=saved.get("runs",0)+1 if isinstance(saved,dict) and saved.get("reviewed",-1)>=reviewed else 1
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps({"reviewed":reviewed,"runs":runs}),encoding="utf-8")
    return runs


def set_aside_issue(root:Path,checkpoint_root:Path)->dict:
    """Publish what the current issue has ready and put aside the rest, without relying on anything that may have failed."""
    manifest=load_json(root/"content/it/manifest.json"); issue=select_next_issue(manifest)
    try: publish_reviewed_pages(root,checkpoint_root)
    except Exception: pass # Nothing was written: the pages wait with the others.
    manifest_path=root/"content/it/manifest.json"; manifest=load_json(manifest_path); entry=manifest["issues"][str(issue)]
    try: expected=[canonical_page_ref(page["page"]) for item in _load_extracted(root,issue) for page in item["pages"]]
    except Exception: expected=[]
    before=pending_pages(entry); missing=[page for page in expected if page not in entry["translated_pages"]]
    # The fewest attempts that put something aside: after the sequence it is tried again before anything else.
    if missing: entry["pending_pages"]={page:before.get(page,0)+MAX_PAGE_ATTEMPTS for page in sorted(missing,key=page_sort_key)}
    entry["pending_titles"]=entry.get("pending_titles",0)+MAX_TITLE_ATTEMPTS; entry["translation_complete"]=False
    apply_issue_changes(root,{"content/it/manifest.json":(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode("utf-8")})
    return {"candidate_issue":issue,"writes_performed":True,"model_invoked":False,"translation_complete_after_commit":False,
            "pending_pages":entry.get("pending_pages",{}),"pending_titles":entry["pending_titles"],"set_aside_without_progress":True}


def execute_issue(root:Path,translator:Callable[[str],str],*,apply:bool=False,reviewer:Callable[[str],str]|None=None,corrector:Callable[[str],str]|None=None)->dict:
    report=audit(root); issue=report.get("candidate_issue")
    if report.get("source_coverage_blocked"):
        raise ValueError("Translation blocked: existing page records lack authorized source coverage")
    if apply and reviewer is None:
        raise ValueError("Live translation cannot certify an issue without iterative editorial self-review")
    if issue is None: return {"candidate_issue":None,"model_invoked":False,"writes_performed":False,"sequence_complete":True}
    articles=_load_extracted(root,issue)
    existing_dir=root/"content/it/issues"/str(issue)/"pages"
    authorized_page_ids={canonical_page_ref(page["page"]) for item in articles for page in item["pages"]}
    stored_page_ids={page_from_filename(path.stem) for path in existing_dir.glob("*.json") if path.is_file()} if existing_dir.exists() else set()
    orphaned=sorted(stored_page_ids-authorized_page_ids,key=page_sort_key)
    if orphaned:
        raise ValueError(f"Issue {issue}: existing page records lack authorized source coverage: {orphaned}")
    existing={}; repair_tasks=[]; footer_repair_tasks=[]; page_updates={}; legacy_footer_migration_ids=set()
    for item in articles:
        for page in item["pages"]:
            path=_record_path(root,issue,str(page["page"]))
            if path.is_file():
                record=load_json(path)
                page_id=str(page["page"])
                translated_count=_validate_existing_record(
                    record,issue,item["source_file"],page,
                    allow_prefix_repair=(issue,page_id) in PREFIX_REPAIR_ALLOWLIST
                )
                existing[page_id]=record
                legacy_footer_split=_legacy_footer_split(record,page)
                current_record=record
                if legacy_footer_split is not None:
                    body_translations,footer_translations=legacy_footer_split
                    current_record=dict(record)
                    current_record["translation"]="\n\n".join(body_translations)
                    current_record["footers"]=footer_translations
                    page_updates[page_id]=current_record
                    legacy_footer_migration_ids.add(page_id)
                if not _footer_translations_complete(current_record,page):
                    footer_repair_tasks.append({"article":item["article"],"page":{
                        **page,"source_heading":"","paragraphs":[],"captions":[]
                    },"record":current_record})
                if translated_count<len(page.get("paragraphs",[])):
                    missing_page={**page,"paragraphs":page["paragraphs"][translated_count:],
                                  "source_heading":"","captions":[]}
                    if page.get("paragraph_types") is not None:
                        missing_page["paragraph_types"]=page["paragraph_types"][translated_count:]
                    repair_tasks.append({"article":item["article"],"page":missing_page,
                                         "record":record,"existing_paragraph_count":translated_count})
    new_records=[]; calls=0; review_calls=0
    checkpoint_root=Path(os.environ.get("CINEFEX_CHECKPOINT_DIR","")) if os.environ.get("CINEFEX_CHECKPOINT_DIR") else None
    def checkpoint_path(page_id):
        return checkpoint_root/f"issue-{issue}"/"pages"/f"{page_filename(page_id)}.json" if checkpoint_root else None
    def progress_path(page_id,kind="progress"):
        return checkpoint_root/f"issue-{issue}"/"pages"/f"{page_filename(page_id)}.{kind}.json" if checkpoint_root else None
    def read_progress(page_id,source_page,kind="progress"):
        path=progress_path(page_id,kind)
        if path is None or not path.is_file(): return None
        try: payload=load_json(path)
        except ValueError: return None
        fingerprint=hashlib.sha256(json.dumps(source_page,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()
        if (not isinstance(payload,dict) or payload.get("schema")!=1 or payload.get("issue")!=issue or
            str(payload.get("page"))!=str(page_id) or payload.get("source_fingerprint")!=fingerprint or
            not isinstance(payload.get("progress"),dict)):
            return None
        return payload["progress"]
    def write_progress(page_id,source_page,state,kind="progress"):
        path=progress_path(page_id,kind)
        if path is None: return
        fingerprint=hashlib.sha256(json.dumps(source_page,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()
        payload={"schema":1,"issue":issue,"page":str(page_id),"source_fingerprint":fingerprint,"progress":state}
        path.parent.mkdir(parents=True,exist_ok=True)
        descriptor,temp_name=tempfile.mkstemp(prefix=f".{path.name}.",dir=path.parent)
        try:
            with os.fdopen(descriptor,"w",encoding="utf-8") as stream:
                json.dump(payload,stream,ensure_ascii=False,separators=(",",":")); stream.flush(); os.fsync(stream.fileno())
            os.replace(temp_name,path)
        except Exception:
            try: os.unlink(temp_name)
            except FileNotFoundError: pass
            raise
    def clear_progress(page_id):
        for kind in ("progress","repair","footers","review"):
            path=progress_path(page_id,kind)
            if path is not None: path.unlink(missing_ok=True)
    def resumable(page_id,source_page,kind):
        return {"resume":read_progress(page_id,source_page,kind),"progress":lambda state: write_progress(page_id,source_page,state,kind)}
    def read_checkpoint(page_id,source_page):
        source_file=next(item["source_file"] for item in articles if any(str(p["page"])==str(page_id) for p in item["pages"]))
        return _load_page_checkpoint(checkpoint_path(page_id),issue,page_id,source_page,source_file)
    def write_checkpoint(page_id,source_page,record,stage,titles=False,terms=False):
        path=checkpoint_path(page_id)
        if path is None: return
        fingerprint=hashlib.sha256(json.dumps(source_page,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()
        payload={"schema":1,"issue":issue,"page":str(page_id),"source_fingerprint":fingerprint,
                 "stage":stage,"record":record,"context":True,"titles":titles,"terms":terms}
        path.parent.mkdir(parents=True,exist_ok=True)
        descriptor,temp_name=tempfile.mkstemp(prefix=f".{path.name}.",dir=path.parent)
        try:
            with os.fdopen(descriptor,"w",encoding="utf-8") as stream:
                json.dump(payload,stream,ensure_ascii=False,separators=(",",":")); stream.flush(); os.fsync(stream.fileno())
            os.replace(temp_name,path)
        except Exception:
            try: os.unlink(temp_name)
            except FileNotFoundError: pass
            raise
    def metadata_checkpoint_path(key):
        return checkpoint_root/f"issue-{issue}"/"metadata"/f"{key}.json" if checkpoint_root else None
    def read_metadata_checkpoint(key,source):
        path=metadata_checkpoint_path(key)
        if path is None or not path.is_file(): return None
        try: payload=load_json(path)
        except ValueError: return None
        fingerprint=hashlib.sha256(json.dumps(source,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()
        if (not isinstance(payload,dict) or payload.get("schema")!=1 or payload.get("issue")!=issue or
            payload.get("key")!=key or payload.get("source_fingerprint")!=fingerprint or
            payload.get("stage") not in ("translated","reviewed") or "value" not in payload):
            return None
        return payload
    def write_metadata_checkpoint(key,source,value,stage):
        path=metadata_checkpoint_path(key)
        if path is None: return
        fingerprint=hashlib.sha256(json.dumps(source,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()
        payload={"schema":1,"issue":issue,"key":key,"source_fingerprint":fingerprint,"stage":stage,"value":value}
        path.parent.mkdir(parents=True,exist_ok=True)
        descriptor,temp_name=tempfile.mkstemp(prefix=f".{path.name}.",dir=path.parent)
        try:
            with os.fdopen(descriptor,"w",encoding="utf-8") as stream:
                json.dump(payload,stream,ensure_ascii=False,separators=(",",":")); stream.flush(); os.fsync(stream.fileno())
            os.replace(temp_name,path)
        except Exception:
            try: os.unlink(temp_name)
            except FileNotFoundError: pass
            raise
    def counted_translator(prompt):
        nonlocal calls
        calls+=1
        return translator(prompt)
    def counted_corrector(prompt):
        nonlocal calls
        calls+=1
        return (corrector or translator)(prompt)
    def counted_reviewer(prompt):
        nonlocal review_calls
        review_calls+=1
        return reviewer(prompt) if reviewer is not None else ""
    repair_by_id={str(task["page"]["page"]):task for task in repair_tasks}
    footer_by_id={str(task["page"]["page"]):task for task in footer_repair_tasks}
    certified=load_json(root/"content/it/manifest.json")["issues"].get(str(issue),{}).get("reviewed_pages",{})
    known_terms=[]; briefs={}; finished={}; article_titles_of={}; unread={}
    failures_path=checkpoint_root/f"issue-{issue}"/"failures.json" if checkpoint_root else None
    try: failures={str(key):int(value) for key,value in load_json(failures_path).items()} if failures_path and failures_path.is_file() else {}
    except (ValueError,TypeError,AttributeError): failures={}
    def save_failures():
        if failures_path is None: return
        failures_path.parent.mkdir(parents=True,exist_ok=True); temporary=failures_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(failures),encoding="utf-8"); os.replace(temporary,failures_path)
    def context_source(position):
        return {"title":articles[position]["article"].get("title",""),"pages":articles[position]["pages"]}
    def saved_brief(position):
        if position not in briefs:
            saved=read_metadata_checkpoint(f"context-{position}",context_source(position))
            if saved:
                briefs[position]=saved["value"]
                known_terms.extend(term for term in saved["value"]["terms"] if term not in known_terms and len(known_terms)<80)
        return briefs.get(position)
    # The whole article is read once, before its first page still to translate or review, and only if there is one.
    def article_context(position):
        if saved_brief(position) is None and reviewer is not None:
            source=context_source(position); key=f"article-{position}"
            try: brief=read_article(issue,articles[position]["article"],articles[position]["pages"],known_terms,counted_translator,
                (read_metadata_checkpoint(f"context-{position}-parts",source) or {}).get("value"),
                lambda state: write_metadata_checkpoint(f"context-{position}-parts",source,state,"translated"))
            except Exception as error:
                if not about_the_text(error): raise
                # No page is at fault: the whole article waits for the next run. The brief is a help, so after a few runs the
                # article goes on without it; the titles checked by hand and both reviews are still there.
                failures[key]=failures.get(key,0)+1; save_failures()
                if failures[key]<MAX_BRIEF_ATTEMPTS: unread[position]=error; raise ArticleNotRead() from error
                brief={"summary":"","style":"","people":[],"works":[],"terms":[]}
            write_metadata_checkpoint(f"context-{position}",source,brief,"translated"); saved_brief(position)
            briefs[position]=brief
        brief=briefs.get(position)
        if brief is None: return None
        # The list checked by hand prevails over what the model remembers.
        if position not in article_titles_of:
            article_titles_of[position]=glossary([articles[position]["article"].get("title",""),*_story_sources(root,issue)[0]],article_text(articles[position]["pages"]))
        titles=article_titles_of[position]
        if not titles: return brief
        return {**brief,"works":[work for work in brief["works"] if official(work["original"]) is None],"official_titles":titles,
                "official_titles_rule":"Titoli italiani ufficiali verificati: quando il testo parla di queste opere citale con il titolo italiano, mai con quello originale o con un altro. Le stesse parole usate in senso comune e le opere omonime di altri anni non c'entrano."}
    def previous_text(position,page_id):
        found=""
        for page in articles[position]["pages"]:
            if str(page["page"])==page_id: return found
            found=finished.get(str(page["page"]),{}).get("translation","") or found
        return found

    def complete_page(position,source_page):
        """Translate and review one page, starting from what is already saved."""
        item=articles[position]; page_id=str(source_page["page"])
        prior=read_checkpoint(page_id,source_page)
        # The cache of the checkpoints is gone: the repository remembers which published pages were already certified.
        if prior is None and page_id in usable and certified.get(page_id)==_certificate(source_page,existing[page_id]):
            prior={"stage":"reviewed","record":existing[page_id],"context":True}
        # Pages reviewed before the article context existed are reviewed once more with it; meanwhile they stay publishable.
        # Works still named with the English title are corrected once, and the page then passes both reviews again.
        def english_works(record):
            if reviewer is None: return []
            values=lambda page,text: " ".join([*text,*(page.get("captions") or []),*(page.get("footers") or [])])
            source=values(source_page,source_page.get("paragraphs",[]))
            if not any(original in source for original in WORKS): return []
            return left_in_english(source,values(record,[record.get("translation","")]),(article_context(position) or {}).get("official_titles",[]))
        titles_done=bool(prior and prior.get("titles"))
        if prior and prior["stage"]=="reviewed" and (prior.get("context") or reviewer is None) and (titles_done or not english_works(prior["record"])): return prior["record"]
        current=prior["record"] if prior else usable.get(page_id)
        previous=previous_text(position,page_id); check_terms=current is None or bool(prior and prior.get("terms"))
        if current is None:
            partial=read_progress(page_id,source_page)
            translated_page=_translate_page_units(
                issue,item["article"],source_page,counted_translator,
                progress=lambda state: write_progress(page_id,source_page,state),resume=partial,
                context=article_context(position),previous=previous)
            current=build_page_record(issue,item["article"],item["source_file"],source_page,translated_page)
            refuse_english(page_id,source_page,current)
            write_checkpoint(page_id,source_page,current,"translated",terms=True)
            clear_progress(page_id)
        elif not prior:
            current=dict(page_updates.get(page_id) or current)
            if page_id in repair_by_id:
                task=repair_by_id[page_id]
                translated=_translate_page_units(issue,item["article"],task["page"],counted_translator,context=article_context(position),previous=current.get("translation",""),**resumable(page_id,task["page"],"repair"))
                original=current.get("translation","")
                addition="\n\n".join(translated["paragraphs"])
                current["translation"]=original+("\n\n" if original else "")+addition
                if source_page.get("paragraph_types") is not None:
                    current["blocks"]=list(current.get("blocks",[]))+[
                        {"type":kind,"text":value} for kind,value in zip(
                            task["page"].get("paragraph_types",[]),translated["paragraphs"],strict=True)]
            if page_id in footer_by_id:
                task=footer_by_id[page_id]
                translated=_translate_page_units(issue,item["article"],task["page"],counted_translator,context=article_context(position),**resumable(page_id,task["page"],"footers"))
                current["footers"]=translated["footers"]
            if page_id in legacy_footer_migration_ids:
                current=page_updates.get(page_id,current)
            write_checkpoint(page_id,source_page,current,"translated")
        if reviewer is not None:
            if check_terms: current=keep_terms(item,source_page,current)
            wrong=[] if titles_done else english_works(current)
            if wrong:
                current=correct_works(item,source_page,current,wrong); titles_done=True
                write_checkpoint(page_id,source_page,current,"translated",True); clear_progress(page_id)
            heading=current.get("heading")
            current=_review_page_batch(item["article"],[(source_page,current)],
                lambda prompt: counted_reviewer(prompt),counted_corrector,article_context(position),
                read_progress(page_id,source_page,"review"),lambda state: write_progress(page_id,source_page,state,"review"),
                failures.get(page_id,0))[0]
            _validate_existing_record(current,issue,item["source_file"],source_page,
                allow_prefix_repair=(issue,page_id) in PREFIX_REPAIR_ALLOWLIST)
            # A review must not bring the English title back.
            if _heading_in_english(source_page,current): current["heading"]=heading
            if not _footer_translations_complete(current,source_page):
                raise ValueError(f"Issue {issue} page {page_id}: editorial self-review left footer translations incomplete")
            refuse_english(page_id,source_page,current)
            write_checkpoint(page_id,source_page,current,"reviewed",True)
            clear_progress(page_id)
        return current
    def correct_works(item,source_page,record,wrong):
        return correct(item,source_page,record,["Cita queste opere con il titolo italiano ufficiale, adattando articoli e preposizioni: "+"; ".join(wrong)])
    def keep_terms(item,source_page,record):
        """A technical term that came back translated is corrected in its block, not by translating the whole page again."""
        for _ in range(MAX_TITLE_REQUESTS):
            wrong=_record_term_problems(source_page,record)
            if not wrong: break
            record=correct(item,source_page,record,[f"In questo blocco i termini tecnici devono restare in inglese, senza traduzioni come schermo blu o cattura del movimento ({name}), "
                f"almeno tante volte quante nell'originale: «{text[:200]}»" for name,text in wrong])
            write_checkpoint(str(source_page["page"]),source_page,record,"translated",terms=True)
        wrong=_record_term_problems(source_page,record)
        if wrong: raise ValueError(f"Issue {issue} page {source_page['page']}: technical terms not kept in English: "+"; ".join(name for name,_ in wrong))
        return record
    def correct(item,source_page,record,problems):
        """Only a new candidate for the reviews: an answer that cannot be used leaves the page as it is."""
        from translation_self_review import _correct_directly
        details={"issues":problems}
        try:
            fixed=json.loads(_correct_directly("",json.dumps(record,ensure_ascii=False),details,counted_corrector))
            _validate_existing_record(fixed,issue,item["source_file"],source_page,allow_prefix_repair=(issue,str(source_page["page"])) in PREFIX_REPAIR_ALLOWLIST)
        except (ValueError,EditorialReviewError): return record
        except RuntimeError as error:
            if "max_completion_tokens" in str(error): return record
            raise
        return fixed
    def refuse_english(page_id,source_page,record):
        english=untranslated_blocks(source_page,record)+(["heading"] if _heading_in_english(source_page,record) else [])
        if not english: return
        clear_progress(page_id)
        if checkpoint_path(page_id) is not None: checkpoint_path(page_id).unlink(missing_ok=True)
        raise ValueError(f"Issue {issue} page {page_id}: blocks still in English: {', '.join(english)}")

    # A published page that is still in English is translated again from the source.
    sources={str(page["page"]):page for item in articles for page in item["pages"]}
    usable={page_id:record for page_id,record in existing.items()
            if not untranslated_blocks(sources[page_id],record) and not _heading_in_english(sources[page_id],record)}
    # The numeric order, except that a page which has already failed in earlier runs waits for the others. A page with an
    # unusable answer is left for the next run and the others go on; several in a row are a fault, not difficult texts.
    # Quota, network and availability still end the run at once.
    failed=None; in_a_row=0; retries=0
    order=[(position,page) for position,item in enumerate(articles) for page in item["pages"]]
    order.sort(key=lambda entry: failures.get(str(entry[1]["page"]),0))
    entry_now=load_json(root/"content/it/manifest.json")["issues"].get(str(issue),{})
    already_pending=pending_pages(entry_now); already_titles=entry_now.get("pending_titles",0)
    page_ids={str(page["page"]) for _,page in order}
    exhausted=[page_id for page_id,count in failures.items() if page_id in page_ids and count>=MAX_PAGE_ATTEMPTS]
    set_aside={page_id:already_pending.get(page_id,0)+failures[page_id] for page_id in exhausted} if len(exhausted)<=MAX_PENDING_PAGES and len(exhausted)<len(order) and issue not in (1,2) else {}
    for position,source_page in order:
        page_id=str(source_page["page"])
        if page_id in set_aside or position in unread: continue # Tried again after the whole sequence, or in the next run.
        known=page_id in failures
        if known and retries==MAX_RETRIES_PER_RUN: continue
        try: finished[page_id]=complete_page(position,source_page)
        except ArticleNotRead: continue
        except Exception as error:
            if about_the_text(error):
                failures[page_id]=failures.get(page_id,0)+1; save_failures()
                error.failed_page=page_id; error.failures=failures[page_id]; in_a_row+=not known; retries+=known
                if failed is None or error.failures>failed.failures: failed=error
                if in_a_row<MAX_FAILURES_IN_A_ROW: continue
                error.failed_page=failed.failed_page; error.failures=failed.failures
            raise
        in_a_row=0
        if failures.pop(page_id,None) is not None: save_failures()
    if failed is None and unread: failed=next(iter(unread.values()))
    if failed is not None: raise failed # The reviewed pages are published; titles and certificate need all of them.
    for _,source_page in [(position,page) for position,item in enumerate(articles) for page in item["pages"]]:
        page_id=str(source_page["page"])
        if page_id not in finished: continue
        current=finished[page_id]
        if page_id not in existing: new_records.append(current)
        elif current!=existing[page_id]: page_updates[page_id]=current
    def ask_titles(prompt,parse,sources):
        # The long dash is forbidden in titles: the ordinary one says the same.
        try: return parse(counted_translator(prompt).replace("–","-"),sources)
        except ValueError as error:
            return parse(counted_translator("La risposta precedente è stata rifiutata ("+str(error)+"). Rispetta esattamente tutte le istruzioni che seguono.\n\n"+prompt).replace("–","-"),sources)
    def italian_titles(prompt,parse,sources,story=False,values=None):
        """Every title in Italian. Those of known works come from the list; the others are asked again, saying what is wrong."""
        def settle(titles,existing=False):
            return [value if existing and title_problem(source,value,story) is None else official(source) or value.replace("–","-")
                    for source,value in zip(sources,titles,strict=True)]
        # Terms are asked again only for new titles: those already published are not checked for them.
        def problem_of(source,value,fresh=values is None):
            missing=missing_vfx_terms(source,value) if fresh else []
            return title_problem(source,value,story) or (f"questi termini tecnici devono restare in inglese: {', '.join(missing)}" if missing else None)
        works=glossary(sources)
        rule=("TITOLI ITALIANI UFFICIALI VERIFICATI, da usare sempre: "+json.dumps(works,ensure_ascii=False)+"\n\n" if works else "")
        values=settle(values,True) if values is not None else settle(ask_titles(rule+prompt,parse,sources))
        for attempt in range(MAX_TITLE_REQUESTS+1):
            wrong=[(source,value,problem_of(source,value)) for source,value in zip(sources,values,strict=True)]
            wrong=[item for item in wrong if item[2]]
            if not wrong: return values
            if attempt==MAX_TITLE_REQUESTS: raise ValueError(f"Issue {issue}: {len(wrong)} titles are not in Italian: "+", ".join(f"{'sidebar' if story else 'article'} {place+1}" for place,(source,value) in enumerate(zip(sources,values,strict=True)) if problem_of(source,value)))
            again=[source for source,_,_ in wrong]
            reasons="\n".join(f"- {source} → «{value}»: {problem}" for source,value,problem in wrong)
            fixed=dict(zip(again,ask_titles("Questi titoli sono stati rifiutati. Traducili in italiano, senza lasciare parole inglesi:\n"+reasons+"\n\n"+rule+build_story_titles_prompt(issue,again),
                                            parse_story_titles_response,again),strict=True))
            values=settle([fixed.get(source,value) for source,value in zip(sources,values,strict=True)])
    def metadata():
        """Titles of the stories and of the articles, and related entries, translated and reviewed."""
        source_titles,existing_titles=_story_sources(root,issue)
        if existing_titles and reviewer is not None: existing_titles=italian_titles("",None,source_titles,True,existing_titles)
        story_source={"titles":source_titles}
        if existing_titles is None and source_titles:
            saved=read_metadata_checkpoint("story-titles",story_source)
            if saved:
                titles=saved["value"]
            else:
                titles=italian_titles(build_story_titles_prompt(issue,source_titles),parse_story_titles_response,source_titles,True)
                write_metadata_checkpoint("story-titles",story_source,titles,"translated")
        else:
            titles=existing_titles or []
        article_titles_source=[item["article"]["title"] for item in articles]
        existing_article_titles=[item["article"].get("title_it") for item in articles]
        if not article_titles_source or any(not isinstance(value,str) or not value.strip() for value in article_titles_source):
            raise ValueError(f"Issue {issue}: article title inventory is empty or invalid")
        article_source={"titles":article_titles_source}
        if all(value is None for value in existing_article_titles):
            saved=read_metadata_checkpoint("article-titles",article_source)
            if saved:
                article_titles=saved["value"]
            else:
                article_titles=italian_titles(build_article_titles_prompt(issue,article_titles_source),parse_article_titles_response,article_titles_source)
                write_metadata_checkpoint("article-titles",article_source,article_titles,"translated")
        elif all(isinstance(value,str) and value.strip() for value in existing_article_titles):
            article_titles=list(existing_article_titles) if reviewer is None else italian_titles("",None,article_titles_source,False,list(existing_article_titles))
        else:
            raise ValueError(f"Issue {issue}: partial or inconsistent existing article title translations")
        related_plan=plan_related_translations(root,issue)
        related_source={"titles":related_plan["missing"]}
        if related_plan["missing"]:
            saved=read_metadata_checkpoint("related-titles",related_source)
            if saved:
                related_titles=saved["value"]
            else:
                from translation_prompt import parse_related_titles_response
                related_titles=dict(zip(related_plan["missing"],ask_titles(related_plan["prompt"],parse_related_titles_response,related_plan["missing"]),strict=True))
                write_metadata_checkpoint("related-titles",related_source,related_titles,"translated")
        else:
            related_titles={}
        related_titles={name:official(name) or value for name,value in related_titles.items()}
        related_all={**related_plan["mapping"],**related_titles}
        if any(name not in related_all for name in related_plan["names"]):
            raise ValueError(f"Issue {issue}: related-title translations are incomplete")
        if reviewer is not None:
            from translation_self_review import iteratively_self_review
            metadata_source_value={"story_titles":source_titles,"article_titles":article_titles_source,
                                   "related_titles":dict(zip(related_plan["names"],related_plan["names"],strict=True))}
            metadata_candidate_value={"story_titles":titles,"article_titles":article_titles,
                                      "related_titles":{name:related_all[name] for name in related_plan["names"]}}
            metadata_review_fingerprint={"source":metadata_source_value,"candidate":metadata_candidate_value}
            saved=read_metadata_checkpoint("reviewed-metadata",metadata_review_fingerprint)
            if saved and saved["stage"]=="reviewed":
                reviewed=saved["value"]
            else:
                metadata_source=json.dumps(metadata_source_value,ensure_ascii=False)
                metadata_candidate=json.dumps(metadata_candidate_value,ensure_ascii=False)
                reviewed_metadata=iteratively_self_review(metadata_source,metadata_candidate,counted_reviewer,counted_corrector,
                    (read_metadata_checkpoint("metadata-review",metadata_review_fingerprint) or {}).get("value"),
                    lambda state: write_metadata_checkpoint("metadata-review",metadata_review_fingerprint,state,"translated"))
                reviewed=json.loads(reviewed_metadata.replace("–","-"))
                write_metadata_checkpoint("reviewed-metadata",metadata_review_fingerprint,reviewed,"reviewed")
            # The reviews can improve a title, not bring back the English one or a title that is not the official one.
            def keep_italian(sources,before,after,story=False):
                if not isinstance(after,list) or len(after)!=len(before): return after
                return [value if isinstance(value,str) and title_problem(source,value,story) is None else old for source,old,value in zip(sources,before,after,strict=True)]
            titles=keep_italian(source_titles,titles,reviewed["story_titles"],True)
            article_titles=keep_italian(article_titles_source,article_titles,reviewed["article_titles"])
            related_all=reviewed["related_titles"]
            related_titles={name:related_all[name] for name in related_plan["names"]}
            if (not isinstance(titles,list) or not isinstance(article_titles,list) or not isinstance(related_all,dict) or
                any(not isinstance(value,str) or not value.strip() for value in titles+article_titles+list(related_all.values()))):
                raise ValueError(f"Issue {issue}: editorial self-review returned an empty or invalid metadata translation")
            # The last gate: without every title in Italian the issue is not complete, and the Reader keeps showing Traduzione in corso.
            wrong=[f"sidebar {index+1}" for index,(source,value) in enumerate(zip(source_titles,titles,strict=True)) if title_problem(source,value,True)]
            wrong+=[f"article {index+1}" for index,(source,value) in enumerate(zip(article_titles_source,article_titles,strict=True)) if title_problem(source,value)]
            wrong+=[f"page {page_id}" for page_id,record in finished.items() if _heading_in_english(sources[page_id],record)]
            if wrong: raise ValueError(f"Issue {issue}: titles not in Italian: {', '.join(wrong)}")
        return source_titles,titles,article_titles_source,article_titles,existing_article_titles,related_plan,related_titles,related_all
    titles_set_aside=0
    try: source_titles,titles,article_titles_source,article_titles,existing_article_titles,related_plan,related_titles,related_all=metadata()
    except Exception as error:
        if not about_the_text(error) or issue in (1,2): raise
        failures["titles"]=failures.get("titles",0)+1; save_failures()
        # As for a page: the pages are all there, and titles that never pass must not keep the other issues waiting. The issue
        # is not complete until they are in Italian, and they are asked again after the sequence.
        if failures["titles"]<MAX_TITLE_ATTEMPTS: raise
        titles_set_aside=already_titles+failures["titles"]
        source_titles=titles=article_titles_source=article_titles=existing_article_titles=[]; related_plan={"names":[]}; related_titles=related_all={}
    changes=build_issue_changes(root,issue,articles,new_records,titles,article_titles,related_titles,page_updates,allow_existing_overwrite=reviewer is not None,allow_verified_review=issue in (1,2) and reviewer is not None,pending=set_aside,
        reviewed_pages={str(page["page"]):_certificate(page,finished[str(page["page"])]) for item in articles for page in item["pages"] if str(page["page"]) in finished} if set_aside or titles_set_aside else None,pending_titles=titles_set_aside)
    title_translations=(
        [{"type":"storia","original":source,"italiano":translated} for source,translated in zip(source_titles,titles,strict=True)] +
        [{"type":"articolo","original":source,"italiano":translated} for source,translated in zip(article_titles_source,article_titles,strict=True)] +
        [{"type":"correlata","original":source,"italiano":related_all[source]} for source in related_plan["names"]]
    )
    source_page_count=sum(len(item["pages"]) for item in articles)
    new_page_ids=sorted((canonical_page_ref(record["page"]) for record in new_records),key=page_sort_key)
    footer_repair_ids=sorted((canonical_page_ref(task["page"]["page"]) for task in footer_repair_tasks),key=page_sort_key)
    if not apply:
        return {"candidate_issue":issue,"article_count":len(articles),"source_page_count":source_page_count,
                "existing_page_count":len(existing),"new_page_ids":new_page_ids,
                "new_page_count":len(new_records),"updated_page_count":len(page_updates),"updated_page_ids":sorted(page_updates,key=page_sort_key),"footer_repair_count":len(footer_repair_tasks),"footer_repair_ids":footer_repair_ids,"legacy_footer_migration_count":len(legacy_footer_migration_ids),"story_count":len(source_titles),"article_title_count":len(article_titles_source),
                "article_title_new_count":sum(value is None for value in existing_article_titles),
                "related_title_count":len(related_plan["names"]), "related_new_count":len(related_titles),
                "repaired_page_count":len(page_updates),"repaired_page_ids":sorted(page_updates,key=page_sort_key),
                "repaired_paragraph_count":sum(len(task["page"]["paragraphs"]) for task in repair_tasks),
                "title_translations":title_translations,"translator_calls":calls+review_calls,"reviewer_calls":review_calls,
                "model_invoked":(calls+review_calls)>0,"writes_performed":False,"staged_file_count":len(changes),
                "translation_complete_after_commit":reviewer is not None and not set_aside and not titles_set_aside,"pending_pages":set_aside,"pending_titles":titles_set_aside,"verified_after_commit":json.loads(changes["content/it/manifest.json"].decode("utf-8"))["issues"][str(issue)]["verified"],"editorial_review_complete":reviewer is not None,"retroactive_review":issue in (1,2),"retro_review_blockers":report.get("retro_review_blockers",[])}
    written=apply_issue_changes(root,changes,allow_existing_page_updates=set(page_updates))
    return {"candidate_issue":issue,"article_count":len(articles),"source_page_count":source_page_count,
            "existing_page_count":len(existing),"new_page_ids":new_page_ids,
            "new_page_count":len(new_records),"updated_page_count":len(page_updates),"updated_page_ids":sorted(page_updates,key=page_sort_key),
            "footer_repair_count":len(footer_repair_tasks),"footer_repair_ids":footer_repair_ids,
            "legacy_footer_migration_count":len(legacy_footer_migration_ids),
            "story_count":len(source_titles),"article_title_count":len(article_titles_source),
            "article_title_new_count":sum(value is None for value in existing_article_titles),
            "related_title_count":len(related_plan["names"]),"related_new_count":len(related_titles),
            "repaired_page_count":len(page_updates),"repaired_page_ids":sorted(page_updates,key=page_sort_key),
            "repaired_paragraph_count":sum(len(task["page"]["paragraphs"]) for task in repair_tasks),
            "title_translations":title_translations,"translator_calls":calls+review_calls,"reviewer_calls":review_calls,"model_invoked":(calls+review_calls)>0,"writes_performed":True,"written_files":written,
            "translation_complete_after_commit":reviewer is not None and not set_aside and not titles_set_aside,"pending_pages":set_aside,"pending_titles":titles_set_aside,"verified_after_commit":load_json(root/"content/it/manifest.json")["issues"][str(issue)]["verified"],"editorial_review_complete":reviewer is not None,"retroactive_review":issue in (1,2)}

ROOT = Path(__file__).resolve().parents[1]

def main()->int:
    import argparse,sys
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--execute',action='store_true',help='perform one issue after Gemini Free Tier gates pass')
    mode.add_argument('--publish-reviewed',action='store_true',help='write the pages already reviewed of an incomplete issue; no model call')
    options=parser.parse_args()
    if options.publish_reviewed:
        directory=os.environ.get("CINEFEX_CHECKPOINT_DIR")
        try:
            if not directory: raise ValueError("CINEFEX_CHECKPOINT_DIR is required")
            print(json.dumps(publish_reviewed_pages(ROOT,Path(directory)),ensure_ascii=False))
        except Exception as exc:
            print(json.dumps({"blocked":True,"error":str(exc) if isinstance(exc,(OSError,ValueError,RuntimeError)) else f"Unexpected {type(exc).__name__}","model_invoked":False,"writes_performed":False},ensure_ascii=False),file=sys.stderr)
            return 2
        return 0
    if os.environ.get("CINEFEX_TRANSLATION_LIVE_ENABLED") != "true":
        print(json.dumps({"blocked":True,"reason":"live translation gate is disabled","model_invoked":False,"writes_performed":False}))
        return 2
    for gate in ("GEMINI_ZERO_COST_CONFIRMED", "GEMINI_PRIVACY_CONFIRMED"):
        if os.environ.get(gate) != "true":
            print(json.dumps({"blocked":True,"reason":f"required gate {gate} is not confirmed","model_invoked":False,"writes_performed":False}))
            return 2
    if not os.environ.get("GEMINI_API_KEY"):
        print(json.dumps({"blocked":True,"reason":"GEMINI_API_KEY secret is unavailable","model_invoked":False,"writes_performed":False}))
        return 2
    calls=0
    try:
        from gemini_translation import run_gemini_prompt,CORRECTION_RESPONSE_SCHEMA,REVIEW_RESPONSE_SCHEMA
        def counted_translator(prompt):
            nonlocal calls
            calls+=1
            return run_gemini_prompt(prompt)
        def counted_corrector(prompt):
            nonlocal calls
            calls+=1
            return run_gemini_prompt(prompt,response_schema=CORRECTION_RESPONSE_SCHEMA)
        def counted_reviewer(prompt):
            return run_gemini_prompt(prompt,response_schema=REVIEW_RESPONSE_SCHEMA)
        result=execute_issue(ROOT,counted_translator,apply=True,reviewer=counted_reviewer,corrector=counted_corrector)
    except Exception as exc:
        directory=os.environ.get("CINEFEX_CHECKPOINT_DIR")
        if directory and about_the_text(exc) and count_run_without_progress(ROOT,Path(directory))>=MAX_RUNS_WITHOUT_PROGRESS:
            result=set_aside_issue(ROOT,Path(directory))
            print(f"::warning::Fascicolo {result['candidate_issue']}: nessun avanzamento in {MAX_RUNS_WITHOUT_PROGRESS} run. Messo da parte, si passa al successivo.",file=sys.stderr)
            print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
        # The text of an unexpected error could quote the page: only its name is written.
        known=isinstance(exc,(OSError,ValueError,RuntimeError))
        print(json.dumps({"blocked":True,"error":str(exc) if known else f"Unexpected {type(exc).__name__}","model_invoked":calls>0,"translator_calls":calls,"writes_performed":False},ensure_ascii=False),file=sys.stderr)
        if getattr(exc,"failures",0)>=3:
            print(f"::warning::Pagina {exc.failed_page}: {exc.failures} tentativi non riusciti. Le altre pagine proseguono; questa va controllata.",file=sys.stderr)
        return 2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
