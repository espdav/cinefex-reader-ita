"""Canonical Reader page references and their on-disk filenames."""
from __future__ import annotations
import re

_PAGE_REF=re.compile(r"^[1-9][0-9]*(?:\.(?:0|[1-9][0-9]*))?$")

def canonical_page_ref(value)->str:
    if isinstance(value,bool):
        raise ValueError(f"Invalid Reader page reference: {value!r}")
    if isinstance(value,int):
        value=str(value)
    if not isinstance(value,str) or not _PAGE_REF.fullmatch(value):
        raise ValueError(f"Invalid Reader page reference: {value!r}")
    return value

def page_filename(value)->str:
    return canonical_page_ref(value).zfill(3)

def page_from_filename(stem:str)->str:
    if not isinstance(stem,str) or not stem:
        raise ValueError(f"Invalid Reader page filename stem: {stem!r}")
    if stem.isdigit():
        page=canonical_page_ref(str(int(stem)))
    else:
        page=canonical_page_ref(stem)
    if page_filename(page)!=stem:
        raise ValueError(f"Non-canonical Reader page filename: {stem!r}")
    return page

def page_sort_key(value):
    page=canonical_page_ref(value)
    if "." not in page:
        return (int(page),0,0)
    whole,fraction=page.split(".",1)
    return (int(whole),1,int(fraction))

def part_ref(ref:str,index:int,earlier_articles:int=0)->str:
    """Name of one part of a page that is divided: 20 is the first part, 20.2 the second one in the same article.

    A page shared with earlier articles of the issue (the end of one and the beginning of another) continues from .11, .21…
    The Reader follows the same rule in assets/js/reading-view.js."""
    if index==0 and earlier_articles==0: return ref
    if not 0<=index<9: raise ValueError(f"Page {ref}: too many parts")
    return f"{ref}.{earlier_articles*10+index+1}"

def issue_page_ref(articles:list[dict],position:int,local:str)->str:
    """Name in the whole issue of a page named inside the article at this position."""
    def refs(article): return {str((article.get("pageAliases") or {}).get(str(ref),ref)) for ref in article.get("refs",[])}
    base,index=local,0
    if local not in refs(articles[position]):
        base,_,part=local.rpartition(".")
        if base not in refs(articles[position]): return local
        index=int(part)-1
    return part_ref(base,index,sum(base in refs(article) for article in articles[:position]))
