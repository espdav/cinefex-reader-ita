#!/usr/bin/env python3
"""Context of a whole article for the translation of its single pages.

One request reads the complete authorized source of an article and returns a short brief: what the article is about, people,
works, recurring terms with their Italian form, tone. Every page of the article is then translated and reviewed with the same
brief. It helps to understand and to stay consistent: it is never a source of content.
"""
from __future__ import annotations
import json
from typing import Callable
from translation_prompt import VFX_PRESERVATION_INSTRUCTION

# About 30,000 tokens: the free limit of tokens per minute is not published, so a longer article is read in consecutive
# parts, each saved before the next one.
MAX_SOURCE_CHARACTERS=120000
MAX_BRIEF_CHARACTERS=6000
MAX_PREVIOUS_CHARACTERS=800
LISTS={"people":("name","role",40),"works":("original","italian",30),"terms":("original","italian",50)}
NOTE=("CONTESTO DELL'ARTICOLO — Serve soltanto a capire il testo e a usare sempre gli stessi termini. Non è materiale da tradurre: "
      "non aggiungere al testo informazioni che si trovano solo qui. In caso di differenze vale sempre il materiale sorgente.\n")


def article_text(pages:list[dict])->str:
    parts=[]
    for page in pages:
        values=[page.get("source_heading",""),*page.get("paragraphs",[]),*page.get("captions",[]),*page.get("footers",[])]
        parts.append("\n".join(value for value in values if value.strip()))
    return "\n\n".join(part for part in parts if part)


def build_context_prompt(issue:int,article:dict,text:str,known:list[dict],previous:dict|None=None)->str:
    return ("LETTURA PREPARATORIA — Sei un traduttore editoriale di Cinefex. Leggi per intero l'articolo in inglese prima di tradurlo e "
        "prepara una scheda di lavoro in italiano. Usa soltanto ciò che è scritto nell'articolo: non dedurre e non inventare. "
        "Restituisci esclusivamente JSON nella forma "
        '{"summary":"argomento e svolgimento, al massimo 900 caratteri","style":"tono e registro, al massimo 200 caratteri",'
        '"people":[{"name":"nome esatto","role":"ruolo, poche parole"}],"works":[{"original":"titolo originale","italian":"titolo da usare"}],'
        '"terms":[{"original":"termine ricorrente","italian":"forma italiana da usare sempre"}]}. '
        "Al massimo 40 persone, 30 opere e 50 termini, cominciando dai più ricorrenti. Per le opere usa il titolo italiano ufficiale solo se certo, "
        "altrimenti l'originale; Star Wars resta sempre Star Wars. "+VFX_PRESERVATION_INSTRUCTION+
        (" Mantieni le forme già scelte negli articoli precedenti dello stesso fascicolo: "+json.dumps(known,ensure_ascii=False) if known else "")+
        ("\n\nSCHEDA DELLA PARTE PRECEDENTE DELLO STESSO ARTICOLO, da completare:\n"+json.dumps(previous,ensure_ascii=False) if previous else "")+
        "\n\nARTICOLO COMPLETO:\n"+json.dumps({"context_article":str(article.get("title","")),"issue":issue,"author":str(article.get("author","")),"text":text},ensure_ascii=False))


def parse_context_response(response:str)->dict:
    raw=response.strip()
    if raw.startswith("```") and raw.endswith("```"): raw="\n".join(raw.splitlines()[1:-1])
    try: payload=json.loads(raw,strict=False)
    except json.JSONDecodeError: raise ValueError("Article context is not valid JSON") from None
    if not isinstance(payload,dict) or not isinstance(payload.get("summary"),str) or not payload["summary"].strip():
        raise ValueError("Article context has no summary")
    style=payload.get("style")
    brief={"summary":payload["summary"].strip()[:1200],"style":style.strip()[:300] if isinstance(style,str) else ""}
    for field,(first,second,limit) in LISTS.items():
        values=payload.get(field,[])
        if not isinstance(values,list): raise ValueError(f"Article context {field} must be an array")
        # An incomplete entry is of no use, and it is not a reason to do without the others.
        brief[field]=[{first:item[first].strip()[:120],second:item[second].strip()[:120]} for item in values
                      if isinstance(item,dict) and all(isinstance(item.get(key),str) and item[key].strip() for key in (first,second))][:limit]
    while len(json.dumps(brief,ensure_ascii=False))>MAX_BRIEF_CHARACTERS:
        longest=max(LISTS,key=lambda field:len(brief[field]))
        if not brief[longest]: break
        brief[longest].pop() # The least frequent are at the end.
    return brief


def read_article(issue:int,article:dict,pages:list[dict],known:list[dict],translator:Callable[[str],str],
                 resume:dict|None=None,save:Callable[[dict],None]|None=None)->dict:
    text=article_text(pages); brief=None; begin=0
    if resume: brief,begin=resume["brief"],resume["next"]
    for start in range(begin,max(len(text),1),MAX_SOURCE_CHARACTERS):
        prompt=build_context_prompt(issue,article,text[start:start+MAX_SOURCE_CHARACTERS],known,brief)
        try: brief=parse_context_response(translator(prompt))
        except ValueError as error:
            # One request to repair the format, as for the pages; then the run stops and resumes from here.
            brief=parse_context_response(translator(prompt.replace("\n\nARTICOLO COMPLETO:\n",f"\n\nLa risposta precedente è stata rifiutata ({error}). Restituisci soltanto il JSON richiesto."+"\n\nARTICOLO COMPLETO:\n",1)))
        if save is not None and start+MAX_SOURCE_CHARACTERS<len(text): save({"brief":brief,"next":start+MAX_SOURCE_CHARACTERS})
    return brief


def with_context(prompt:str,brief:dict|None,previous:str="")->str:
    """Adds the brief and the end of the Italian text just before, ahead of the material to translate."""
    marker="MATERIALE SORGENTE JSON:\n"
    if marker not in prompt or not (brief or previous): return prompt
    extra=NOTE+json.dumps(brief,ensure_ascii=False)+"\n\n" if brief else ""
    if previous.strip():
        extra+=("FINE DEL TESTO ITALIANO PRECEDENTE — Solo per continuità, anche se una frase prosegue da una pagina all'altra: non ripeterlo.\n"
                +json.dumps(previous.strip()[-MAX_PREVIOUS_CHARACTERS:],ensure_ascii=False)+"\n\n")
    return prompt.replace(marker,extra+marker,1)
