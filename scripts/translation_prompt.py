#!/usr/bin/env python3
"""Build and validate constrained English-to-Italian editorial translation prompts."""
from __future__ import annotations
import json,re

VFX_TERMS=("motion capture","mocap","VFX","CGI","compositing","matte painting","matchmoving","rotoscoping","keying","chroma key","wire removal","motion control","photogrammetry","rendering","render pass","green screen",
           "greenscreen","blue screen","bluescreen","CG","matte painter")
RENDERING_RULE=("Per rendering decide il contesto: resta in inglese quando è il calcolo delle immagini al computer; quando significa disegno "
    "o illustrazione va tradotto così (disegno, illustrazione), mai lasciato in inglese.")
VFX_PRESERVATION_INSTRUCTION=(
    "Conserva in inglese i termini tecnici VFX consolidati, senza tradurli o parafrasarli: "
    + ", ".join(VFX_TERMS) + ". Mantieni la forma inglese anche quando il resto della frase è tradotto. "
    "In particolare motion capture e mocap non diventano mai cattura movimento. "
    "Al plurale la forma inglese resta al singolare: due matte painting. Bluescreen e greenscreen non diventano schermo blu e schermo verde. "
    +RENDERING_RULE+" "
    "Applica la regola a paragrafi, titoli, didascalie, biografie, crediti e voci correlate."
)

# How each term may be written: the Italian text can use the singular for a plural, or another spelling of the same term.
_VARIANTS={"motion capture":r"motion[- ]captur(?:e|ed)","motion control":r"motion[- ]control(?:led)?","matte painting":r"matte[- ]paintings?",
           "wire removal":r"wire[- ]removals?","render pass":r"render[- ]pass(?:es)?","chroma key":r"chroma[- ]?key"}
# Repeated in almost every sentence: Italian may say them once, but must keep them and not use a literal translation.
_KEPT_ONCE=(("CG",r"CGI?",None),("matte painter",r"matte[- ]paint(?:er|ing)s?",None),
            ("bluescreen",r"blue[- ]?screens?",r"(?:schermo|schermi|fondale|fondali) blu"),
            ("greenscreen",r"green[- ]?screens?",r"(?:schermo|schermi|fondale|fondali) verd[ei]"))
_ONCE={"CG","matte painter","bluescreen","blue screen","greenscreen","green screen"}

def _count(pattern:str,text:str)->int:
    return len(re.findall(r"(?<!\w)(?:"+pattern+r")(?!\w)",text,flags=re.IGNORECASE))

def missing_vfx_terms(source:str,translated:str)->list[str]:
    """Terms of the source that the translation does not keep in English. Rendering is left to the reviews: it can also be a drawing."""
    missing=[]
    for term in VFX_TERMS:
        if term=="rendering" or term in _ONCE: continue
        pattern=_VARIANTS.get(term,re.escape(term))
        if _count(pattern,translated)<_count(pattern,source): missing.append(term)
    for term,pattern,literal in _KEPT_ONCE:
        if _count({"CG":"CG","matte painter":r"matte[- ]painters?"}.get(term,pattern),source) and (not _count(pattern,translated) or literal and _count(literal,translated)): missing.append(term)
    return missing

def build_translation_prompt(issue: int, article: dict, pages: list[dict]) -> str:
    if not pages: raise ValueError("A translation request must contain at least one source page")
    payload_pages=[]
    for page in pages:
        if not isinstance(page,dict): raise ValueError("Source page must be an object")
        paragraphs,captions,footers=page.get("paragraphs"),page.get("captions"),page.get("footers",[])
        if not isinstance(paragraphs,list) or not isinstance(captions,list) or not isinstance(footers,list) or any(not isinstance(v,str) for v in footers):
            raise ValueError(f"Issue {issue} page {page.get('page')}: invalid source blocks")
        payload={"page":str(page.get("page","")),"source_heading":str(page.get("source_heading","")),"paragraphs":paragraphs,"captions":captions,"footers":footers}
        if "paragraph_types" in page:
            types=page["paragraph_types"]
            if not isinstance(types,list) or len(types)!=len(paragraphs) or any(t not in ("p","h2") for t in types):
                raise ValueError(f"Issue {issue} page {page.get('page')}: invalid paragraph type mapping")
            payload["paragraph_types"]=types
        payload_pages.append(payload)
    if any(not p["page"] for p in payload_pages): raise ValueError("Every source page must have a page reference")
    source={"issue":issue,"article_id":str(article.get("id","")),"article_title":str(article.get("title","")),"author":str(article.get("author","")),"pages":payload_pages}
    return (
      "Sei un traduttore editoriale professionista dall'inglese all'italiano per Cinefex. Traduci esclusivamente il materiale fornito.\n\n"
      "REQUISITI OBBLIGATORI\n"
      "1. Traduci integralmente ogni paragrafo e didascalia: non riassumere, omettere o aggiungere fatti.\n"
      "2. Restituisci esattamente lo stesso numero di pagine, paragrafi, didascalie e blocchi footer nello stesso ordine. Ogni elemento paragraphs corrisponde a un singolo blocco testuale; ogni elemento captions a una figura, anche se la didascalia sorgente è vuota. Non unire né dividere elementi.\n"
      "3. Le didascalie restano distinte dal testo editoriale. Traduci anche biografie e crediti contenuti nei footer, mantenendoli separati e nello stesso ordine.\n"
      "4. Se paragraph_types è presente, conserva la corrispondenza p/h2.\n"
      "5. Conserva nomi propri. Star Wars deve restare sempre Star Wars. Usa titoli italiani ufficiali solo se certi; altrimenti conserva l'originale.\n"
      "6. Mantieni significato, fatti, citazioni, tono, numeri, date e misure. Italiano idiomatico, senza calchi o interpretazioni.\n"
      "7. Se source_heading è vuoto, heading deve essere vuoto; se presente, traducilo. Non modificare l'autore.\n"
      "8. Controllo bilingue per omissioni/aggiunte e revisione monolingue dell'italiano.\n"
      "9. "+VFX_PRESERVATION_INSTRUCTION+"\n\n"
      "Restituisci soltanto JSON valido nella forma "
      '{"pages":[{"page":"numero","heading":"titolo o stringa vuota","paragraphs":["paragrafo"],"captions":["didascalia"],"footers":["biografia o credito"]}]} . '
      "Nessun altro campo.\n\nMATERIALE SORGENTE JSON:\n"+json.dumps(source,ensure_ascii=False,separators=(",",":"))
    )

def term_problems(source:dict,translated:dict)->list[tuple[str,str]]:
    """Technical terms that the blocks of a page do not keep in English: name of the block with the terms, and its text."""
    found=[]
    for field,name in (("heading","heading"),("paragraphs","paragraph"),("captions","caption"),("footers","footer")):
        if field=="heading": pairs=[(str(source.get("source_heading","")),translated.get("heading") or "")]
        else: pairs=zip(source.get(field,[]),translated.get(field) or [],strict=True)
        for index,(original,value) in enumerate(pairs):
            missing=missing_vfx_terms(original,value)
            if missing: found.append((f"{name}{'' if field=='heading' else f' {index+1}'}: {', '.join(missing)}",value))
    return found

def parse_translation_response(response: str, source_pages: list[dict]) -> list[dict]:
    raw=response.strip()
    if raw.startswith("```") and raw.endswith("```"):
        lines=raw.splitlines()
        if len(lines)<3: raise ValueError("Copilot returned an incomplete code fence")
        raw="\n".join(lines[1:-1]).strip()
    try: payload=json.loads(raw)
    except json.JSONDecodeError as exc: raise ValueError(f"Copilot response is not strict JSON: {exc}") from exc
    if not isinstance(payload,dict) or set(payload)!={"pages"} or not isinstance(payload["pages"],list): raise ValueError("Copilot response must contain only a pages array")
    if len(payload["pages"])!=len(source_pages): raise ValueError("Copilot changed the number of source pages")
    validated=[]
    for source,translated in zip(source_pages,payload["pages"],strict=True):
        if not isinstance(translated,dict) or set(translated)!={"page","heading","paragraphs","captions","footers"}: raise ValueError("Translated page has an invalid or unexpected schema")
        ref=str(source.get("page",""))
        if translated["page"]!=ref: raise ValueError(f"Copilot changed page order or identity at {ref}")
        heading=translated["heading"]
        if not isinstance(heading,str) or (bool(source.get("source_heading"))!=bool(heading.strip())): raise ValueError(f"Issue page {ref}: translated heading is missing or unexpected")
        paragraphs,original=translated["paragraphs"],source.get("paragraphs")
        if not isinstance(paragraphs,list) or len(paragraphs)!=len(original): raise ValueError(f"Issue page {ref}: paragraph count does not match the source")
        if any(not isinstance(v,str) or (src.strip() and not v.strip()) or (not src.strip() and v.strip()) for v,src in zip(paragraphs,original,strict=True)): raise ValueError(f"Issue page {ref}: paragraph translation is empty, unexpected, or invalid")
        captions,original_captions=translated["captions"],source.get("captions")
        if not isinstance(captions,list) or len(captions)!=len(original_captions): raise ValueError(f"Issue page {ref}: caption count does not match the source")
        if any(not isinstance(v,str) or (src.strip() and not v.strip()) or (not src.strip() and v.strip()) for v,src in zip(captions,original_captions,strict=True)):
            raise ValueError(f"Issue page {ref}: caption translation is empty, unexpected, or invalid")
        footers,original_footers=translated["footers"],source.get("footers",[])
        if not isinstance(footers,list) or len(footers)!=len(original_footers):
            raise ValueError(f"Issue page {ref}: footer count does not match the source")
        if any(not isinstance(v,str) or (src.strip() and not v.strip()) or (not src.strip() and v.strip()) for v,src in zip(footers,original_footers,strict=True)):
            raise ValueError(f"Issue page {ref}: footer translation is empty, unexpected, or invalid")
        validated.append({"page":ref,"heading":heading,"paragraphs":paragraphs,"captions":captions,"footers":footers})
    return validated

# The title of an article is not the title of a work: told to keep the original when in doubt, the model left whole titles in
# English, and the check on the titles refused them without end.
TITLE_RULE=("Per film, serie, libri e altre opere usa il titolo italiano ufficiale quando lo conosci con certezza; altrimenti lascia com'è soltanto "
    "il nome dell'opera. Tutte le altre parole del titolo vanno sempre tradotte: un titolo resta identico all'originale solo se è formato "
    "unicamente da nomi propri, da opere che in Italia mantengono il titolo originale o da termini tecnici VFX. ")

def build_story_titles_prompt(issue:int,stories:list[str])->str:
    if not stories or any(not isinstance(t,str) or not t.strip() for t in stories): raise ValueError("Story source titles must be a non-empty list of strings")
    return ("Traduci in italiano i titoli delle storie Cinefex. Mantieni ordine e cardinalità. Restituisci soltanto JSON "
      'nella forma {"titles":[...]}. '+TITLE_RULE+
      "Star Wars deve restare esattamente Star Wars. Non usare il trattino lungo –; usa - se necessario. "
      "Mantieni invariati nomi di persone, aziende, studi e marchi. "+VFX_PRESERVATION_INSTRUCTION+"\n"+
      json.dumps({"issue":issue,"source_titles":stories},ensure_ascii=False))

def parse_story_titles_response(response:str,stories:list[str])->list[str]:
    try: payload=json.loads(response.strip())
    except json.JSONDecodeError as exc: raise ValueError(f"Story title response is not strict JSON: {exc}") from exc
    if not isinstance(payload,dict) or set(payload)!={"titles"}: raise ValueError("Story title response must contain only a titles array")
    titles=payload["titles"]
    if not isinstance(titles,list) or len(titles)!=len(stories): raise ValueError("Story title count does not match source")
    for source,title in zip(stories,titles,strict=True):
        if not isinstance(title,str) or not title.strip(): raise ValueError("Story title translation is empty or invalid")
        if source=="Star Wars" and title!="Star Wars": raise ValueError("Star Wars title must remain unchanged")
        if "–" in title: raise ValueError("Long dash is forbidden in translated story titles")
    return titles

MAX_TRANSLATION_PROMPT_CHARACTERS = 14000

def chunk_translation_pages(issue:int,article:dict,pages:list[dict],max_characters:int=MAX_TRANSLATION_PROMPT_CHARACTERS)->list[list[dict]]:
    """Split only at page boundaries so every source paragraph/caption stays intact."""
    if not pages: raise ValueError("Cannot chunk an empty page list")
    if not isinstance(max_characters,int) or max_characters<1000:
        raise ValueError("Prompt chunk limit must be at least 1000 characters")
    chunks=[]; current=[]
    for page in pages:
        candidate=current+[page]
        if len(build_translation_prompt(issue,article,candidate))<=max_characters:
            current=candidate
            continue
        if not current:
            raise ValueError(f"Issue {issue} page {page.get('page')}: one complete page exceeds the prompt safety limit")
        chunks.append(current); current=[page]
        if len(build_translation_prompt(issue,article,current))>max_characters:
            raise ValueError(f"Issue {issue} page {page.get('page')}: one complete page exceeds the prompt safety limit")
    if current: chunks.append(current)
    return chunks

MAX_TRANSLATION_PROMPT_CHARACTERS = 14000

def chunk_translation_pages(issue:int,article:dict,pages:list[dict],max_characters:int=MAX_TRANSLATION_PROMPT_CHARACTERS)->list[list[dict]]:
    """Split only at page boundaries so every source paragraph/caption stays intact."""
    if not pages: raise ValueError("Cannot chunk an empty page list")
    if not isinstance(max_characters,int) or max_characters<1000:
        raise ValueError("Prompt chunk limit must be at least 1000 characters")
    chunks=[]; current=[]
    for page in pages:
        candidate=current+[page]
        if len(build_translation_prompt(issue,article,candidate))<=max_characters:
            current=candidate
            continue
        if not current:
            raise ValueError(f"Issue {issue} page {page.get('page')}: one complete page exceeds the prompt safety limit")
        chunks.append(current); current=[page]
        if len(build_translation_prompt(issue,article,current))>max_characters:
            raise ValueError(f"Issue {issue} page {page.get('page')}: one complete page exceeds the prompt safety limit")
    if current: chunks.append(current)
    return chunks

def build_related_titles_prompt(issue:int,names:list[str])->str:
    if not names or any(not isinstance(name,str) or not name.strip() for name in names):
        raise ValueError("Related-title source values must be a non-empty list")
    return (
      "Traduci in italiano le voci correlate di Cinefex. Sono nomi di franchise, opere, categorie editoriali, persone o aziende. "
      "Usa il titolo italiano ufficiale soltanto quando è certo; altrimenti conserva l'originale. "
      "Non tradurre nomi di persone, aziende, studi o marchi. Star Wars deve restare esattamente Star Wars. "
      +VFX_PRESERVATION_INSTRUCTION+" Non usare il trattino lungo –. Mantieni ordine e cardinalità e restituisci soltanto JSON "
      'nella forma {"titles":[...]}.\n'+json.dumps({"issue":issue,"related_source_titles":names},ensure_ascii=False)
    )

UNCHANGED_NAMES=frozenset(("Star Wars","Industrial Light & Magic","Christopher Nolan","George Lucas","Dick Smith","James Cameron","Phil Tippett","Ray Harryhausen","Rick Baker","Robert Zemeckis","Willis O'Brien"))

def parse_related_titles_response(response:str,names:list[str])->list[str]:
    try: payload=json.loads(response.strip())
    except json.JSONDecodeError as exc: raise ValueError(f"Related-title response is not strict JSON: {exc}") from exc
    if not isinstance(payload,dict) or set(payload)!={"titles"}:
        raise ValueError("Related-title response must contain only a titles array")
    titles=payload["titles"]
    if not isinstance(titles,list) or len(titles)!=len(names):
        raise ValueError("Related-title count does not match source")
    for source,title in zip(names,titles,strict=True):
        if not isinstance(title,str) or not title.strip(): raise ValueError("Related-title translation is empty or invalid")
        if "–" in title: raise ValueError("Long dash is forbidden in related titles")
    # Names and technical terms do not depend on the answer: when it changes them, the original is the right form.
    return [source if source in UNCHANGED_NAMES or missing_vfx_terms(source,title) else title for source,title in zip(names,titles,strict=True)]

def build_article_titles_prompt(issue:int,titles:list[str])->str:
    if not titles or any(not isinstance(title,str) or not title.strip() for title in titles):
        raise ValueError("Article title source values must be a non-empty list")
    return (
      "Traduci in italiano i titoli e sottotitoli editoriali degli articoli Cinefex. "
      +TITLE_RULE+"Conserva nomi di persone, aziende, studi, marchi e termini tecnici. "+VFX_PRESERVATION_INSTRUCTION+" "
      "Star Wars deve restare sempre esattamente Star Wars. Non usare il trattino lungo –; se necessario usa il trattino breve -. "
      "Mantieni ordine e cardinalità, senza aggiungere spiegazioni. Restituisci soltanto JSON nella forma "
      '{"titles":[...]}.\n'+json.dumps({"issue":issue,"source_article_titles":titles},ensure_ascii=False)
    )

def parse_article_titles_response(response:str,titles:list[str])->list[str]:
    try: payload=json.loads(response.strip())
    except json.JSONDecodeError as exc: raise ValueError(f"Article-title response is not strict JSON: {exc}") from exc
    if not isinstance(payload,dict) or set(payload)!={"titles"} or not isinstance(payload["titles"],list):
        raise ValueError("Article-title response must contain only a titles array")
    translated=payload["titles"]
    if len(translated)!=len(titles): raise ValueError("Article-title count does not match source")
    for source,title in zip(titles,translated,strict=True):
        if not isinstance(title,str) or not title.strip(): raise ValueError("Article-title translation is empty or invalid")
        if source=="Star Wars" and title!="Star Wars": raise ValueError("Star Wars article title must remain unchanged")
        if "–" in title: raise ValueError("Long dash is forbidden in article titles")
    return translated
