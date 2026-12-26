#!/usr/bin/env python3
"""Two-pass iterative editorial self-review for structured translation responses."""
from __future__ import annotations
import hashlib
import json
from typing import Callable
DIMENSIONS=("completezza","fedelta_semantica_fattuale","italiano_naturale_corretto","tono_registro","terminologia_nomi_propri","coerenza_interna","precisione_numeri_misure_citazioni","struttura_didascalie")
class EditorialReviewError(RuntimeError):
    """Fail-closed review error; messages never include source or translation text."""
def _same_shape(original,corrected):
    if type(original) is not type(corrected): return False
    if isinstance(original,dict): return original.keys()==corrected.keys() and all(_same_shape(original[k],corrected[k]) for k in original)
    if isinstance(original,list): return len(original)==len(corrected) and all(_same_shape(a,b) for a,b in zip(original,corrected,strict=True))
    if isinstance(original,str): return True
    return original==corrected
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
    critical,issues,corrected=result.get("critical_errors"),result.get("issues"),result.get("corrected_output")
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
    if "corrected_output" not in result: raise EditorialReviewError("Editorial reviewer omitted corrected_output")
    if corrected is None:
        return result,candidate
    if not isinstance(corrected,str) or not corrected.strip(): raise EditorialReviewError("Editorial reviewer correction must be a non-empty JSON string")
    try:
        before=json.loads(candidate)
    except json.JSONDecodeError:
        raise EditorialReviewError("Translation candidate is not valid JSON") from None
    try:
        corrected_text=_strip_review_json_fence(corrected)
        # The correction is JSON inside a JSON string: a line break in a block (a list of names) often arrives as a
        # real one, which strict parsing refuses. The content is the same and is written again in the proper form.
        after=json.loads(corrected_text,strict=False)
        try: json.loads(corrected_text)
        except json.JSONDecodeError: corrected_text=json.dumps(after,ensure_ascii=False)
    except (TypeError,json.JSONDecodeError,EditorialReviewError):
        raise EditorialReviewError("Editorial correction is not valid JSON") from None
    if not _same_shape(before,after): raise EditorialReviewError("Editorial correction changed the structured output schema")
    # The same content with another layout is not a correction.
    return result,candidate if after==before else corrected_text
def _passed(result):
    return all(result["scores"][key]>=4 for key in DIMENSIONS) and not result["critical_errors"] and not result["issues"]
def _schema_instruction():
    return ('Restituisci esclusivamente JSON valido con questa forma: '
    '{"scores":{"completezza":1,"fedelta_semantica_fattuale":1,"italiano_naturale_corretto":1,"tono_registro":1,"terminologia_nomi_propri":1,"coerenza_interna":1,"precisione_numeri_misure_citazioni":1,"struttura_didascalie":1},"critical_errors":[],"issues":[],"corrected_output":null}. '
    "Se tutti i criteri superano il gate e non ci sono problemi, corrected_output DEVE essere null: non ripetere il candidato. Se correggi qualcosa, inserisci in corrected_output l'intero JSON corretto come stringa. "
    "Ogni voto è un intero 1–5. issues deve essere vuoto solo se non restano omissioni, aggiunte, incertezze o difetti; contiene soltanto difetti da correggere, mai commenti positivi o frasi come «nessun problema». "
    "critical_errors elenca ogni errore critico. corrected_output mantiene esattamente struttura, chiavi, tipi, numero e ordine "
    "delle unità dell'output candidato.")
def _correct_directly(context:str,candidate:str,details:dict,corrector_call:Callable[[str],str])->str:
    """The reviewer found faults without correcting them: the translator corrects them, answering with the plain JSON.

    The result is only a new candidate: both reviews evaluate it again from the start, with the same thresholds."""
    prompt=("CORREZIONE EDITORIALE — Sei un traduttore editoriale italiano per Cinefex. Correggi nel JSON candidato tutti i problemi "
        "segnalati dal revisore, senza omettere o aggiungere contenuti. Mantieni esattamente struttura, chiavi, numero e ordine degli "
        "elementi, nomi propri, numeri e gli a capo. Restituisci soltanto il JSON corretto completo, senza commenti.\n\n"
        "PROBLEMI SEGNALATI:\n"+json.dumps(details,ensure_ascii=False)+context+"\n\nJSON CANDIDATO:\n"+candidate)
    before=json.loads(candidate)
    try: after=json.loads(_strip_review_json_fence(corrector_call(prompt)),strict=False)
    except (TypeError,json.JSONDecodeError): raise EditorialReviewError("Editorial direct correction is not valid JSON") from None
    if not _same_shape(before,after): raise EditorialReviewError("Editorial direct correction changed the structured output schema")
    return candidate if after==before else json.dumps(after,ensure_ascii=False)
def _review_or_request_correction(prompt:str,candidate:str,reviewer_call:Callable[[str],str],
                                  corrector_call:Callable[[str],str]|None=None,context:str="",label:str="")->str:
    # A malformed or schema-invalid provider response stops this run immediately.
    # The translated candidate remains checkpointed and will be reviewed again later.
    result,corrected=_parse_review(reviewer_call(prompt),candidate)
    if _passed(result) and corrected==candidate:
        return candidate
    if corrected!=candidate:
        return corrected
    failed_dimensions=[key for key in DIMENSIONS if result["scores"][key]<4]
    details={"scores":result["scores"],"critical_errors":result["critical_errors"],"issues":result["issues"],
             "failed_dimensions":failed_dimensions}
    correction_prompt=(prompt+"\n\nCORREZIONE OBBLIGATORIA — La valutazione precedente non ha superato il gate. "
        "Non restituire il candidato invariato e non dichiarare il lavoro superato senza correggerlo. "
        "Risolvi tutti i problemi indicati, mantieni esattamente lo schema JSON e inserisci in corrected_output "
        "l'intero JSON corretto come stringa. La risposta di correzione non sostituisce la nuova revisione: "
        "il contenuto corretto sarà sottoposto di nuovo a entrambi i controlli.\nESITO PRECEDENTE: "
        +json.dumps(details,ensure_ascii=False))
    second,repaired=_parse_review(reviewer_call(correction_prompt),candidate)
    if repaired==candidate and corrector_call is not None:
        repaired=_correct_directly(context,candidate,details,corrector_call)
    if repaired==candidate:
        # Counts only: never the findings, which quote the text.
        numbers="; ".join(f"critical {len(r['critical_errors'])}, issues {len(r['issues'])}, below 4: {sum(r['scores'][k]<4 for k in DIMENSIONS)}" for r in (result,second))
        raise EditorialReviewError(f"Editorial review failed after an explicit correction request; checkpoint not certified ({label or 'review'}: {numbers})")
    return repaired
def iteratively_self_review(source_prompt:str,initial_output:str,reviewer_call:Callable[[str],str],
                            corrector_call:Callable[[str],str]|None=None)->str:
    """Run a bilingual pass and a separate Italian-only pass until both pass."""
    if not isinstance(source_prompt,str) or not source_prompt.strip(): raise EditorialReviewError("Editorial review requires the original source prompt")
    try: json.loads(initial_output)
    except (TypeError,json.JSONDecodeError): raise EditorialReviewError("Initial translation response is not valid JSON") from None
    candidate=initial_output
    seen_candidates={hashlib.sha256(candidate.encode('utf-8')).digest()}
    while True:
        bilingual=("REVISIONE BILINGUE — Sei un revisore editoriale italiano. Confronta integralmente la fonte autorizzata "
        "e l'output candidato. Verifica omissioni, aggiunte, alterazioni di senso, fatti, nomi, numeri, misure, citazioni, "
        "terminologia VFX, titoli, didascalie, associazioni figura/testo e struttura. Non inventare contenuti. "
        +_schema_instruction()+"\n\nFONTE E CONTESTO AUTORIZZATI:\n"+source_prompt+"\n\nOUTPUT CANDIDATO:\n"+candidate)
        corrected=_review_or_request_correction(bilingual,candidate,reviewer_call,corrector_call,"\n\nFONTE E CONTESTO AUTORIZZATI:\n"+source_prompt,"bilingual")
        if corrected!=candidate:
            fingerprint=hashlib.sha256(corrected.encode('utf-8')).digest()
            if fingerprint in seen_candidates:
                raise EditorialReviewError("Bilingual editorial review correction cycle detected; checkpoint not certified")
            seen_candidates.add(fingerprint)
            candidate=corrected
            continue
        monolingual=("REVISIONE MONOLINGUE ITALIANA — Esamina soltanto il testo italiano qui sotto, senza consultare o "
        "ricostruire il testo sorgente. Controlla naturalezza, grammatica, sintassi, scorrevolezza, registro editoriale, "
        "coerenza terminologica VFX e uniformità interna. Mantieni invariati fatti, nomi propri, numeri, misure e struttura; "
        "non aggiungere informazioni. "+_schema_instruction()+"\n\nTESTO ITALIANO CANDIDATO:\n"+candidate)
        corrected=_review_or_request_correction(monolingual,candidate,reviewer_call,corrector_call,"","monolingual")
        if corrected!=candidate:
            fingerprint=hashlib.sha256(corrected.encode('utf-8')).digest()
            if fingerprint in seen_candidates:
                raise EditorialReviewError("Monolingual Italian review correction cycle detected; checkpoint not certified")
            seen_candidates.add(fingerprint)
            candidate=corrected
            continue
        return candidate
