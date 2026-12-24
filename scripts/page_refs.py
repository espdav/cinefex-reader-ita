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
