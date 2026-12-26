#!/usr/bin/env python3
"""Recognise source text that came back still in English.

A model can copy a block instead of translating it, and a reviewer of the same model can let it pass. This check is
deterministic: it counts the most common function words of the two languages, sentence by sentence. Names, titles of works,
technical terms and short quotations have too few of them to be reported.
"""
from __future__ import annotations
import re

ENGLISH=frozenset("""the and of to was were with that for his her had has is it he she they we you this which from on at as by but
not have been would could their there when who what our into an are be or its than them these those did does because while about
after before through where how your then so if all only just other some any""".split())
ITALIAN=frozenset("""il lo la i gli le e di del dello della dei degli delle dell che un una uno per con non è era erano si sono nel nello nella
nei negli nelle nell al allo alla ai agli alle all da dal dallo dalla dai dagli dalle dall come più ma ha hanno aveva avevano suo sua suoi
sue questo questa questi queste ho abbiamo ci in a o se anche sul sulla sui sulle sull quando mentre poi così ed ad c l d un'""".split())
CREDIT=re.compile(r"^\s*(?:article|interview|text|story|written|artwork|photographs?|photos?)\s+(?:and\s+\w+\s+)?by\b",re.IGNORECASE)
MINIMUM_ENGLISH_WORDS=4


def _common_words(text:str)->list[str]:
    return [word for word in re.findall(r"(?<![\w'’])[a-zàèéìòù]{3,}",text) if word not in ENGLISH and word not in ITALIAN]


def _english(text:str)->bool:
    words=re.findall(r"[a-zàèéìòù]+",text.casefold())
    english=sum(word in ENGLISH for word in words)
    # In a list of titles only the function words are in lower case: The Stuff That Dreams Are Made Of is not a sentence.
    if len(_common_words(text))<3: return False
    return english>=MINIMUM_ENGLISH_WORDS and english>sum(word in ITALIAN for word in words)


def is_untranslated(source:str,translated:str)->bool:
    """True when the translation, or one of its sentences, is still in English."""
    if not translated.strip(): return False
    if CREDIT.match(source) and CREDIT.match(translated): return True
    if _english(translated): return True
    if " ".join(source.split())==" ".join(translated.split()): # Copied as it is: names and titles have few common words.
        if len(_common_words(translated))>=6: return True
    return any(_english(sentence) for sentence in re.split(r"(?<=[.!?…])[\"”»’)]*\s+",translated))


def untranslated_heading(source:str,translated:str)->bool:
    """A heading identical to the source with English function words: worth asking once more, but titles of works can remain."""
    words=re.findall(r"[a-zàèéìòù]+",translated.casefold())
    return " ".join(source.split()).casefold()==" ".join(translated.split()).casefold() and sum(word in ENGLISH for word in words)>=2


def untranslated_blocks(source_page:dict,record:dict)->list[str]:
    """Names of the blocks of a page record that are still in English; never their text."""
    values=record.get("translation","").split("\n\n")
    sources=[value for value in source_page.get("paragraphs",[])]
    if len(values)!=len(sources): sources=[""]*len(values)
    found=[f"paragraph {index+1}" for index,(source,value) in enumerate(zip(sources,values,strict=True)) if is_untranslated(source,value)]
    for field,name in (("captions","caption"),("footers","footer")):
        originals=source_page.get(field) or []; translated=record.get(field) or []
        if len(originals)!=len(translated): originals=[""]*len(translated)
        found+=[f"{name} {index+1}" for index,(source,value) in enumerate(zip(originals,translated,strict=True)) if isinstance(value,str) and is_untranslated(source,value)]
    return found
