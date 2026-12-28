#!/usr/bin/env python3
"""Two-pass iterative editorial self-review for structured translation responses."""
from __future__ import annotations
import hashlib
import json
import re
from typing import Callable
from translation_prompt import RENDERING_RULE

DIMENSIONS=("completezza","fedelta_semantica_fattuale","italiano_naturale_corretto","tono_registro","terminologia_nomi_propri","coerenza_interna","precisione_numeri_misure_citazioni","struttura_didascalie")
class EditorialReviewError(RuntimeError):
    """Fail-closed review error; messages never include source or translation text."""
def _same_shape(original,corrected):
    if type(original) is not type(corrected): return False
    if isinstance(original,dict): return original.keys()==corrected.keys() and all(_same_shape(original[k],corrected[k]) for k in original)
    if isinstance(original,list): return len(original)==len(corrected) and all(_same_shape(a,b) for a,b in zip(original,corrected,strict=True))
    if isinstance(original,str): return True
    return original==corrected
# The model never rewrites the page: it receives numbered texts and answers with the number and the new text of those to
# correct. The program puts them in their place, so an answer cannot change the structure, whatever it contains.
FIXED_FIELDS={"issue","page","source_file","source_heading","translation_status","notes","type","class"}
def _split_page(value)->bool:
    return isinstance(value,dict) and isinstance(value.get("translation"),str)
def _mirrored_blocks(value)->bool:
    """An indexed page keeps every paragraph twice: in the whole text and in its blocks. It is numbered once."""
    blocks=value.get("blocks")
    return _split_page(value) and isinstance(blocks,list) and all(isinstance(block,dict) for block in blocks) and [block.get("translation",block.get("text")) for block in blocks]==value["translation"].split("\n\n")
def _numbered(value)->list[tuple[tuple,str,str]]:
    """The texts that a review can correct, in order: position, name of the field, text."""
    found=[]
    def walk(item,path,field):
        if isinstance(item,str):
            if item.strip(): found.append((path,field,item))
        elif isinstance(item,list):
            for index,child in enumerate(item): walk(child,(*path,index),field)
        elif isinstance(item,dict):
            for key,child in item.items():
                if key in FIXED_FIELDS or key=="blocks" and _mirrored_blocks(item): continue
                if key=="translation" and _split_page(item):
                    for index,part in enumerate(child.split("\n\n")): walk(part,(*path,key,("paragraph",index)),"paragraph")
                else: walk(child,(*path,key),key)
    walk(value,(),"text")
    return found
def _numbered_text(candidate:str)->str:
    return json.dumps([{"id":number,"field":field,"text":text} for number,(_,field,text) in enumerate(_numbered(json.loads(candidate)),1)],ensure_ascii=False)
def _apply_corrections(candidate:str,corrections)->str:
    """The candidate with the corrected texts. What cannot be used (unknown number, empty text) is left out: the text stays
    as it was and the next review evaluates it again."""
    value=json.loads(candidate); places={str(number):place for number,(place,_,_) in enumerate(_numbered(value),1)}; changed=False
    mirrored=set()
    def look(item,path):
        if isinstance(item,dict):
            if _mirrored_blocks(item): mirrored.add(path)
            for key,child in item.items(): look(child,(*path,key))
        elif isinstance(item,list):
            for index,child in enumerate(item): look(child,(*path,index))
    look(value,())
    for item in corrections if isinstance(corrections,list) else []:
        if not isinstance(item,dict) or not isinstance(item.get("text"),str): continue
        place=places.get(str(item.get("id")).strip()); text=item["text"].replace("\r\n","\n").strip()
        if place is None or not text: continue
        paragraph=place[-1][1] if isinstance(place[-1],tuple) else None
        if paragraph is not None: text=re.sub(r"\n\s*\n","\n",text) # An empty line would divide the paragraph.
        keys=place if paragraph is None else place[:-1]; parent=value
        for key in keys[:-1]: parent=parent[key]
        if paragraph is None:
            if parent[keys[-1]].strip()==text: continue
            parent[keys[-1]]=text
        else:
            parts=parent["translation"].split("\n\n")
            if parts[paragraph].strip()==item["text"].strip() or parts[paragraph].strip()==text: continue
            parts[paragraph]=text; parent["translation"]="\n\n".join(parts)
            if keys[:-1] in mirrored:
                block=parent["blocks"][paragraph]; block["translation" if "translation" in block else "text"]=text
        changed=True
    return json.dumps(value,ensure_ascii=False) if changed else candidate
def _strip_review_json_fence(raw):
    if not isinstance(raw,str):
        raise EditorialReviewError("Editorial reviewer returned malformed JSON")
    text=raw.strip().lstrip("\ufeff")
    if text.startswith("```") and text.endswith("```"):
        lines=text.splitlines()
        if len(lines)>=3 and lines[0].strip().lower() in ("```","```json") and lines[-1].strip()=="```":
            text="\n".join(lines[1:-1]).strip()
    return text

def _decode_review_json(raw):
    try:
        return json.loads(_strip_review_json_fence(raw))
    except (TypeError,json.JSONDecodeError):
        raise EditorialReviewError("Editorial reviewer returned malformed JSON") from None

def _parse_review(raw,candidate):
    result=_decode_review_json(raw)
    if not isinstance(result,dict): raise EditorialReviewError("Editorial reviewer response must be a JSON object")
    scores=result.get("scores")
    if not isinstance(scores,dict) or set(scores)!=set(DIMENSIONS): raise EditorialReviewError("Editorial reviewer score dimensions are incomplete")
    if any(type(scores[k]) is not int or not 1<=scores[k]<=5 for k in DIMENSIONS): raise EditorialReviewError("Editorial reviewer scores must be integers from 1 to 5")
    critical,issues=result.get("critical_errors"),result.get("issues")
    def normalise_findings(value,label):
        if isinstance(value,str):
            return [value] if value.strip() else []
        if not isinstance(value,list):
            raise EditorialReviewError(f"Editorial reviewer {label} must be an array or string")
        normalised=[]
        for item in value:
            if isinstance(item,str) and item.strip():
                normalised.append(item)
            elif isinstance(item,(dict,list)) and item:
                normalised.append(json.dumps(item,ensure_ascii=False,sort_keys=True))
            else:
                raise EditorialReviewError(f"Editorial reviewer {label} contains an empty or invalid finding")
        return normalised
    critical=normalise_findings(critical,"critical_errors")
    issues=normalise_findings(issues,"issues")
    result["critical_errors"],result["issues"]=critical,issues
    return result,_apply_corrections(candidate,result.get("corrections"))
def _passed(result):
    return all(result["scores"][key]>=4 for key in DIMENSIONS) and not result["critical_errors"] and not result["issues"]
def _schema_instruction():
    return ('Restituisci esclusivamente JSON valido con questa forma: '
    '{"scores":{"completezza":1,"fedelta_semantica_fattuale":1,"italiano_naturale_corretto":1,"tono_registro":1,"terminologia_nomi_propri":1,"coerenza_interna":1,"precisione_numeri_misure_citazioni":1,"struttura_didascalie":1},"critical_errors":[],"issues":[],"corrections":[{"id":1,"text":"testo corretto"}]}. '
    "Il testo da valutare è un elenco di blocchi numerati. In corrections metti soltanto i blocchi da correggere, ciascuno con il suo id "
    "e in text il nuovo testo completo di quel blocco; non riportare i blocchi che vanno bene. Se non c'è nulla da correggere, corrections è un elenco vuoto. "
    "Non unire, dividere o spostare i blocchi e conserva gli a capo interni. "
    "Ogni voto è un intero 1–5. issues deve essere vuoto solo se non restano omissioni, aggiunte, incertezze o difetti; contiene soltanto difetti da correggere, mai commenti positivi o frasi come «nessun problema». "
    "critical_errors elenca ogni errore critico.")
def _correct_directly(context:str,candidate:str,details:dict,corrector_call:Callable[[str],str])->str:
    """The reviewer found faults without correcting them: the translator corrects them, answering only with the corrected texts.

    The result is only a new candidate: both reviews evaluate it again from the start, with the same thresholds."""
    prompt=("CORREZIONE EDITORIALE — Sei un traduttore editoriale italiano per Cinefex. Correggi nei blocchi numerati tutti i problemi "
        "segnalati dal revisore, senza omettere o aggiungere contenuti. Mantieni nomi propri, numeri e gli a capo interni. Restituisci "
        'esclusivamente JSON con questa forma: {"corrections":[{"id":1,"text":"testo corretto"}]}, con i soli blocchi da cambiare e il nuovo '
        "testo completo di ciascuno. Non unire, dividere o spostare i blocchi.\n\n"
        "PROBLEMI SEGNALATI:\n"+json.dumps(details,ensure_ascii=False)+context+"\n\nBLOCCHI CANDIDATI:\n"+_numbered_text(candidate))
    try: answer=json.loads(_strip_review_json_fence(corrector_call(prompt)),strict=False)
    except (TypeError,json.JSONDecodeError): raise EditorialReviewError("Editorial direct correction is not valid JSON") from None
    return _apply_corrections(candidate,answer.get("corrections") if isinstance(answer,dict) else answer)
def _review_or_request_correction(prompt:str,candidate:str,reviewer_call:Callable[[str],str],
                                  corrector_call:Callable[[str],str]|None=None,context:str="",label:str="",
                                  findings:dict|None=None,keep_findings:Callable[[dict|None],None]=lambda value:None)->str:
    if findings is not None and corrector_call is not None:
        # An earlier run evaluated this same text and stopped before correcting it: correct it now, without asking again.
        try: repaired=_correct_directly(context,candidate,findings,corrector_call)
        except EditorialReviewError:
            keep_findings(None) # The next run evaluates the text again instead of repeating this same request.
            raise
        keep_findings(None)
        if repaired!=candidate: return repaired
    # A malformed or schema-invalid provider response stops this run immediately.
    # The translated candidate remains checkpointed and will be reviewed again later.
    def summary(result):
        return {"scores":result["scores"],"critical_errors":result["critical_errors"],"issues":result["issues"],
                "failed_dimensions":[key for key in DIMENSIONS if result["scores"][key]<4]}
    def review(text): return _parse_review(reviewer_call(text),candidate)
    result,corrected=review(prompt)
    if _passed(result) and corrected==candidate:
        return candidate
    if corrected!=candidate:
        return corrected
    details=summary(result); keep_findings(details)
    correction_prompt=(prompt+"\n\nCORREZIONE OBBLIGATORIA — La valutazione precedente non ha superato il gate. "
        "Non restituire il candidato invariato e non dichiarare il lavoro superato senza correggerlo. "
        "Risolvi tutti i problemi indicati e inserisci in corrections "
        "il nuovo testo di ogni blocco da correggere. La risposta di correzione non sostituisce la nuova revisione: "
        "il contenuto corretto sarà sottoposto di nuovo a entrambi i controlli.\nESITO PRECEDENTE: "
        +json.dumps(details,ensure_ascii=False))
    second,repaired=review(correction_prompt)
    if repaired==candidate and corrector_call is not None:
        repaired=_correct_directly(context,candidate,details,corrector_call)
    if repaired==candidate:
        keep_findings(None) # Nothing left to try with these: the next run evaluates the text again.
        # Counts only: never the findings, which quote the text.
        numbers="; ".join(f"critical {len(r['critical_errors'])}, issues {len(r['issues'])}, below 4: {sum(r['scores'][k]<4 for k in DIMENSIONS)}" for r in (result,second))
        raise EditorialReviewError(f"Editorial review failed after an explicit correction request; checkpoint not certified ({label or 'review'}: {numbers})")
    return repaired
def iteratively_self_review(source_prompt:str,initial_output:str,reviewer_call:Callable[[str],str],
                            corrector_call:Callable[[str],str]|None=None,
                            resume:dict|None=None,save:Callable[[dict],None]|None=None)->str:
    """Run a bilingual pass and a separate Italian-only pass until both pass.

    After every step save receives the current text and whether it has passed the bilingual pass, so that an interrupted
    review continues from there. A corrected text always restarts from the bilingual pass."""
    if not isinstance(source_prompt,str) or not source_prompt.strip(): raise EditorialReviewError("Editorial review requires the original source prompt")
    try: json.loads(initial_output)
    except (TypeError,json.JSONDecodeError): raise EditorialReviewError("Initial translation response is not valid JSON") from None
    candidate=initial_output; bilingual_passed=False; findings=None
    review_id=hashlib.sha256((source_prompt+"\0"+initial_output).encode("utf-8")).hexdigest()
    if isinstance(resume,dict) and resume.get("review_id")==review_id and isinstance(resume.get("candidate"),str):
        try: same=_same_shape(json.loads(initial_output),json.loads(resume["candidate"]))
        except json.JSONDecodeError: same=False
        if same: candidate=resume["candidate"]; bilingual_passed=resume.get("bilingual_passed") is True; findings=resume.get("findings") if isinstance(resume.get("findings"),dict) else None
    def keep():
        if save is not None: save({"review_id":review_id,"candidate":candidate,"bilingual_passed":bilingual_passed,"findings":findings})
    def keep_findings(value):
        nonlocal findings
        findings=value; keep()
    seen_candidates={hashlib.sha256(candidate.encode('utf-8')).digest()}
    while True:
        bilingual=("REVISIONE BILINGUE — Sei un revisore editoriale italiano. Confronta integralmente la fonte autorizzata "
        "e l'output candidato. Verifica omissioni, aggiunte, alterazioni di senso, fatti, nomi, numeri, misure, citazioni, "
        "terminologia VFX, titoli, didascalie, associazioni figura/testo e struttura. "+RENDERING_RULE+" Non inventare contenuti. "
        +_schema_instruction()+"\n\nFONTE E CONTESTO AUTORIZZATI:\n"+source_prompt+"\n\nOUTPUT CANDIDATO:\n"+_numbered_text(candidate))
        corrected=candidate if bilingual_passed else _review_or_request_correction(bilingual,candidate,reviewer_call,corrector_call,"\n\nFONTE E CONTESTO AUTORIZZATI:\n"+source_prompt,"bilingual",findings,keep_findings)
        if corrected!=candidate:
            fingerprint=hashlib.sha256(corrected.encode('utf-8')).digest()
            if fingerprint in seen_candidates:
                raise EditorialReviewError("Bilingual editorial review correction cycle detected; checkpoint not certified")
            seen_candidates.add(fingerprint)
            candidate=corrected; findings=None; keep()
            continue
        if not bilingual_passed: bilingual_passed=True; keep()
        monolingual=("REVISIONE MONOLINGUE ITALIANA — Esamina soltanto il testo italiano qui sotto, senza consultare o "
        "ricostruire il testo sorgente. Controlla naturalezza, grammatica, sintassi, scorrevolezza, registro editoriale, "
        "coerenza terminologica VFX e uniformità interna. Mantieni invariati fatti, nomi propri, numeri, misure e struttura; "
        "non aggiungere informazioni. "+_schema_instruction()+"\n\nTESTO ITALIANO CANDIDATO:\n"+_numbered_text(candidate))
        corrected=_review_or_request_correction(monolingual,candidate,reviewer_call,corrector_call,"","monolingual",findings,keep_findings)
        if corrected!=candidate:
            fingerprint=hashlib.sha256(corrected.encode('utf-8')).digest()
            if fingerprint in seen_candidates:
                raise EditorialReviewError("Monolingual Italian review correction cycle detected; checkpoint not certified")
            seen_candidates.add(fingerprint)
            candidate=corrected; bilingual_passed=False; findings=None; keep()
            continue
        return candidate
