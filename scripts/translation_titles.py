#!/usr/bin/env python3
"""Titles must be in Italian, and works must have the title with which they were released in Italy (RL-10).

official_titles_it.json is a list prepared and checked by hand: a model does not have to remember these titles. The checks are
deterministic. An error never contains the text of a title: error messages also reach the public logs.
"""
from __future__ import annotations
import json,re
from pathlib import Path

from translation_prompt import VFX_TERMS

_DATA=json.loads((Path(__file__).with_name("official_titles_it.json")).read_text(encoding="utf-8"))
WORKS:dict[str,str]=_DATA["works"]
NAMES:list[str]=_DATA["names"]
ONLY_IN_TITLES=frozenset(_DATA["only_in_titles"])
# English words that are never Italian ones, not even as elisions (all', ha, a, in, i).
ENGLISH=frozenset("""the of and to was were with that for his her had from on by not this which into them their there what when who you your our
out how where through behind is are it its be been""".split())
ARTICLE=re.compile(r"^(?:il|lo|la|i|gli|le|l) ")


def words(text:str)->str:
    """Only words and digits, so that case, line breaks, quotes and dashes do not count."""
    return " ".join(re.findall(r"[^\W_]+",text.casefold()))


_WORKS=sorted(((words(original),italian) for original,italian in WORKS.items()),key=lambda item:-len(item[0]))
_EXACT=dict(_WORKS)
_KEPT=sorted({words(value) for value in [*NAMES,*WORKS.values()]},key=len,reverse=True)


_TECHNICAL=sorted({words(form) for term in (*VFX_TERMS,*_DATA["technical_terms"]) for form in (term,term+"s")},key=len,reverse=True)


def technical(source:str)->bool:
    """A title made only of established VFX terms, which stay in English everywhere (RL-10)."""
    rest=f" {words(source)} "
    for term in _TECHNICAL:
        while f" {term} " in rest: rest=rest.replace(f" {term} "," | ")
    return "|" in rest and not re.search(r"[^\W_]",rest)


def official(source:str)->str|None:
    """The title to use when it is not the model's choice: that of a known work, or a technical term left as it is."""
    return _EXACT.get(words(source)) or (source if technical(source) else None)


def works_in(text:str,titles:bool=False)->list[tuple[str,str]]:
    """Known works named in a title or in a text. A title of a single word counts only at the start of a story title, or before a
    colon: elsewhere speed, next or life are ordinary words."""
    rest=f" {words(text)} "; found=[]
    lead=words(text.split(":",1)[0]) if ":" in text else ""
    for key,italian in _WORKS:
        if f" {key} " not in rest: continue
        if " " not in key and not (rest.strip()==key or lead==key or titles and rest.startswith(f" {key} ")): continue
        found.append((key,italian)); rest=rest.replace(f" {key} "," | ")
    return found


def _without_kept(text:str)->str:
    rest=f" {words(text)} "
    for phrase in _KEPT:
        while f" {phrase} " in rest: rest=rest.replace(f" {phrase} "," | ")
    return rest


def title_problem(source:str,translated:str,story:bool=False)->str|None:
    """Why a title cannot be accepted, or None. The description is for the model, never for the logs."""
    exact=official(source); value=words(translated)
    if exact is not None and words(exact)==words(source): return None if f" {words(exact)} " in f" {value} " else f"il titolo italiano ufficiale è «{exact}»"
    if exact is not None: return None if value==words(exact) else f"il titolo italiano ufficiale è «{exact}»"
    for key,italian in works_in(source,story):
        if words(italian)==key: continue # Nothing to translate: The Avengers Initiative may well become Il progetto Avengers.
        main=re.split(r" - |: ",italian)[0]
        if not any(f" {ARTICLE.sub('',words(form))} " in f" {value} " for form in (italian,main)):
            return f"contiene un'opera il cui titolo italiano ufficiale è «{italian}»"
    rest=_without_kept(translated)
    if any(word in ENGLISH for word in rest.split()): return "è rimasto, almeno in parte, in inglese"
    if value==words(source) and re.search(r"[^\W\d_]{2,}",rest): return "è rimasto identico all'inglese"
    return None


def glossary(titles:list[str],text:str="")->list[dict[str,str]]:
    """Official titles to use in the text of an article: the works in the titles, and in the text those of several words written
    exactly as a title. Works with the same name as another one, and those that keep their title, count only in the titles."""
    keys={key for title in titles for key,_ in works_in(title,True)}
    return [{"original":original,"italian":italian} for original,italian in WORKS.items()
            if words(original) in keys or original!=italian and original not in ONLY_IN_TITLES and re.search(r"[ .]",original)
            and original in text and re.search(r"(?<!\w)"+re.escape(original)+r"(?!\w)",text)]


def left_in_english(source:str,translated:str,entries:list[dict[str,str]])->list[str]:
    """Works of the glossary that a text still names with the original title although they have an Italian one."""
    found=[]
    for entry in entries:
        original,italian=entry["original"],entry["italian"]
        if f" {words(original)} " in f" {words(italian)} ": continue # The Italian title contains the original one.
        pattern=r"(?<!\w)"+re.escape(original)+r"(?!\w)"
        if re.search(pattern,source) and re.search(pattern,translated): found.append(f"{original} → {italian}")
    return found
