#!/usr/bin/env python3
"""Extract authorized indexed text through the reviewed Reader View mapping."""
from __future__ import annotations
import sys
from pathlib import Path

def _reader_tools():
    tools=Path(__file__).resolve().parent/"reader-view"
    if str(tools) not in sys.path: sys.path.insert(0,str(tools))
    try:
        from common import part_text,read_assignment,read_index,validate
    except ImportError as exc:
        raise ValueError("Reader View indexed-source tooling is unavailable") from exc
    return part_text,read_assignment,read_index,validate

def _join_parts(block,pages,part_text):
    pieces=[]
    for i,part in enumerate(block.get("parts",[])):
        value=part_text(part,pages)
        if i and part.get("join")!="": pieces.append(" ")
        pieces.append(value)
    return "".join(pieces).strip()

# The only articles outside the issues 11–40 without a native source: authorized by the user on 26 December 2026 (RL-09).
AUTHORIZED_ARTICLES={55:{"11","12"},70:{"1"},113:{"1"}}

def extract_indexed_article(root:Path,issue:int,article:dict)->dict:
    """One authorized article of an issue whose other articles have a native source."""
    if str(article.get("id")) not in AUTHORIZED_ARTICLES.get(issue,()):
        raise ValueError(f"Issue {issue} article {article.get('id')}: indexed text is not authorized outside issues 11–40")
    _,read_assignment,_,validate=_reader_tools()
    config=read_assignment(root/"issues"/str(issue)/"reading.js")
    validate(config,root)
    return _extract_articles(root,issue,[article])[0]

def extract_issue_indexed_sources(root:Path,issue:int)->list[dict]:
    if not isinstance(issue,int) or not 11<=issue<=40:
        raise ValueError("Indexed extraction is restricted to issues 11–40")
    _,read_assignment,_,validate=_reader_tools()
    config_path=root/"issues"/str(issue)/"reading.js"
    config=read_assignment(config_path)
    if config.get("issue")!=issue or not isinstance(config.get("articles"),list):
        raise ValueError(f"{config_path}: invalid indexed issue configuration")
    if not config["articles"] or any(a.get("format")!="indexed" for a in config["articles"]):
        raise ValueError(f"Issue {issue}: mixed or non-indexed formats require a dedicated extractor")
    # Existing mapping validation checks the source CRCs, UTF-16 offsets,
    # correction ranges, page assignments, and image metadata.
    validate(config,root)
    return _extract_articles(root,issue,config["articles"])

def _extract_articles(root:Path,issue:int,articles:list[dict])->list[dict]:
    part_text,read_assignment,read_index,_=_reader_tools()
    indexed_pages=read_index(root,issue)
    issue_data=read_assignment(root/"issues"/str(issue)/"data.js")
    page_metadata={str(page.get("ref")):page for page in issue_data.get("pages",[]) if isinstance(page,dict)}
    source_file=f"assets/data/search/text/{issue}.js"
    output=[]
    for article in articles:
        refs=[str(ref) for ref in article.get("refs",[])]
        if not refs or len(refs)!=len(set(refs)):
            raise ValueError(f"Issue {issue} article {article.get('id')}: invalid page refs")
        by_page={}
        for ref in refs:
            metadata=page_metadata.get(ref)
            if metadata is None or not isinstance(metadata.get("title"),str):
                raise ValueError(f"Issue {issue} article {article.get('id')}: page title metadata missing for {ref}")
            by_page[ref]={"page":ref,"source_heading":metadata["title"],"paragraphs":[],
                          "paragraph_types":[],"paragraph_classes":[],"captions":[]}
        for block in article.get("blocks",[]):
            if not isinstance(block,dict):
                raise ValueError(f"Issue {issue}: invalid indexed block")
            ref=str(block.get("ref",""))
            if ref not in by_page:
                raise ValueError(f"Issue {issue} article {article.get('id')}: block references unknown page {ref}")
            kind=block.get("type")
            value=_join_parts(block,indexed_pages,part_text)
            if kind in ("p","h2"):
                page=by_page[ref]
                page["paragraphs"].append(value)
                page["paragraph_types"].append(kind)
                classes=[name for name in ("credit","caption","question") if block.get(name)]
                page["paragraph_classes"].append(classes[0] if classes else "")
            elif kind=="figure":
                # One slot per figure, including empty captions, matching indexed-content.js.
                by_page[ref]["captions"].append(value)
            else:
                raise ValueError(f"Issue {issue} article {article.get('id')}: unsupported block type {kind!r}")
        pages=[]
        for ref in refs:
            page=by_page[ref]
            if any(p.strip() for p in page["paragraphs"]) or any(c.strip() for c in page["captions"]):
                pages.append(page)
        if not pages:
            raise ValueError(f"Issue {issue} article {article.get('id')}: no translatable indexed text")
        output.append({
            "issue":issue,"article_id":str(article.get("id","")),
            "title":str(article.get("title","")),"author":str(article.get("author","")),
            "source_file":source_file,"pages":pages
        })
    return output
