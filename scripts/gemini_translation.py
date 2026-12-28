#!/usr/bin/env python3
"""Fail-closed Gemini Developer API Interactions client for Cinefex translation."""
from __future__ import annotations
import json,os,time,urllib.error,urllib.request
from typing import Callable
MODEL="gemini-3.5-flash-lite"
ENDPOINT="https://generativelanguage.googleapis.com/v1beta/interactions"
MAX_REQUESTS_PER_PROCESS = 300
MIN_REQUEST_INTERVAL_SECONDS = 4.1
MAX_OUTPUT_TOKENS = 8192
# Only the texts to correct, by number: never the whole page as JSON inside a string.
CORRECTIONS={"type":"array","items":{"type":"object","properties":{"id":{"type":"integer"},"text":{"type":"string"}},"required":["id","text"]}}
CORRECTION_RESPONSE_SCHEMA={"type":"object","properties":{"corrections":CORRECTIONS},"required":["corrections"]}
REVIEW_RESPONSE_SCHEMA={
    "type":"object",
    "properties":{
        "scores":{"type":"object","properties":{
            "completezza":{"type":"integer"},"fedelta_semantica_fattuale":{"type":"integer"},
            "italiano_naturale_corretto":{"type":"integer"},"tono_registro":{"type":"integer"},
            "terminologia_nomi_propri":{"type":"integer"},"coerenza_interna":{"type":"integer"},
            "precisione_numeri_misure_citazioni":{"type":"integer"},"struttura_didascalie":{"type":"integer"}
        },"required":["completezza","fedelta_semantica_fattuale","italiano_naturale_corretto","tono_registro","terminologia_nomi_propri","coerenza_interna","precisione_numeri_misure_citazioni","struttura_didascalie"]},
        "critical_errors":{"type":"array","items":{"type":"string"}},
        "issues":{"type":"array","items":{"type":"string"}},
        "corrections":CORRECTIONS
    },
    "required":["scores","critical_errors","issues","corrections"]
}
_REQUEST_COUNT=0
_LAST_REQUEST_AT:float|None=None
class GeminiInvocationError(RuntimeError):
    """Provider error with no prompt, response body, or secret in its message."""
    content_related=False # True when the answer depends on this text, not on quota, network or availability.
def _content_error(message:str)->GeminiInvocationError:
    error=GeminiInvocationError(message); error.content_related=True
    return error
# The executor recognises this name and divides the text in smaller requests.
OUTPUT_LIMIT_MESSAGE="Gemini answer reached max_completion_tokens; the text must be divided"
def _reset_rate_state_for_tests():
    global _REQUEST_COUNT,_LAST_REQUEST_AT
    _REQUEST_COUNT=0; _LAST_REQUEST_AT=None
def run_gemini_prompt(prompt:str,*,environ:dict[str,str]|None=None,opener:Callable=urllib.request.urlopen,
                      timeout:int=240,sleep_fn:Callable[[float],None]=time.sleep,
                      clock:Callable[[],float]=time.monotonic,response_schema:dict|None=None)->str:
    """Call Gemini, switching transport and retrying only transient HTTP 503s."""
    global _REQUEST_COUNT,_LAST_REQUEST_AT
    if not isinstance(prompt,str) or not prompt.strip(): raise ValueError("Gemini prompt cannot be empty")
    env=os.environ if environ is None else environ
    key=env.get("GEMINI_API_KEY","")
    if not key: raise GeminiInvocationError("GEMINI_API_KEY secret is unavailable")
    system="Segui rigorosamente le istruzioni dell'utente. Restituisci esclusivamente il contenuto richiesto. Non aggiungere commenti o Markdown."
    response_format={"type":"text","mime_type":"application/json"}
    if response_schema is not None:
        response_format["schema"]=response_schema
    interaction_body={
      "model":MODEL,"input":prompt,"system_instruction":system,"store":False,
      "response_format":[response_format],
      "generation_config":{"max_output_tokens":MAX_OUTPUT_TOKENS,"thinking_level":"minimal"}
    }
    chat_body={
      "model":MODEL,"messages":[{"role":"system","content":system},{"role":"user","content":prompt}],
      "max_tokens":MAX_OUTPUT_TOKENS,"reasoning_effort":"minimal",
      "response_format":{"type":"json_object"},"stream":False
    }
    transports=[
      ("interactions",ENDPOINT,interaction_body,{"x-goog-api-key":key}),
      ("chat-completions","https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",chat_body,{"Authorization":f"Bearer {key}"}),
      ("interactions",ENDPOINT,interaction_body,{"x-goog-api-key":key}),
      ("chat-completions","https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",chat_body,{"Authorization":f"Bearer {key}"})
    ]
    system_headers={"Content-Type":"application/json","Accept":"application/json"}
    last_503=False
    for attempt,(transport,url,body,auth_headers) in enumerate(transports):
        if _REQUEST_COUNT>=MAX_REQUESTS_PER_PROCESS:
            raise GeminiInvocationError("Gemini per-run request ceiling reached; no further attempt")
        now=clock()
        if _LAST_REQUEST_AT is not None:
            delay=MIN_REQUEST_INTERVAL_SECONDS-(now-_LAST_REQUEST_AT)
            if delay>0: sleep_fn(delay); now=clock()
        headers={**system_headers,**auth_headers}
        request=urllib.request.Request(url,data=json.dumps(body,ensure_ascii=False).encode("utf-8"),
            headers=headers,method="POST")
        _REQUEST_COUNT+=1; _LAST_REQUEST_AT=now
        try:
            response=opener(request,timeout=timeout)
            with response: raw=response.read()
        except urllib.error.HTTPError as exc:
            if exc.code==429:
                try:
                    from translation_cooldown import record_cooldown
                    record_cooldown(exc.read(), exc.headers, env.get("CINEFEX_CHECKPOINT_DIR"))
                except Exception:
                    raise GeminiInvocationError("Gemini HTTP 429; cooldown checkpoint could not be persisted; no retry") from None
                raise GeminiInvocationError("Gemini Free Tier quota/rate limit reached; stopped and checkpointed for delayed resume; no retry") from None
            if exc.code==403: raise GeminiInvocationError("Gemini access denied or Free Tier unavailable; no retry") from None
            if exc.code==503 and attempt<len(transports)-1:
                last_503=True
                # Backoff grows across transport attempts; the global rate gate still applies.
                sleep_fn(min(4.1*(2**attempt),12.3))
                continue
            if exc.code==503:
                raise GeminiInvocationError("Gemini returned HTTP 503 on both supported API transports; bounded recovery exhausted") from None
            if exc.code==400:
                try: detail=exc.read(); rejected_key=b"API_KEY" in detail or b"API key" in detail
                except Exception: rejected_key=False
                if rejected_key: raise GeminiInvocationError("Gemini rejected the API key; no further attempt") from None
            raise (_content_error if exc.code==400 else GeminiInvocationError)(f"Gemini HTTP error {exc.code}; no further attempt and no checkpoint write") from None
        except (urllib.error.URLError,TimeoutError,OSError):
            raise GeminiInvocationError("Gemini network request failed or timed out; no retry") from None
        try: data=json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError):
            raise GeminiInvocationError("Gemini returned invalid JSON; no retry") from None
        if not isinstance(data,dict): raise GeminiInvocationError("Gemini returned an invalid response; no retry")
        if transport=="interactions":
            if data.get("status")=="incomplete": raise _content_error(OUTPUT_LIMIT_MESSAGE)
            if data.get("status") not in (None,"completed"):
                raise _content_error("Gemini interaction did not complete; no retry")
            steps=data.get("steps")
            if not isinstance(steps,list): raise GeminiInvocationError("Gemini interaction has no steps; no retry")
            parts=[]
            for step in steps:
                if not isinstance(step,dict) or step.get("type")!="model_output": continue
                content=step.get("content")
                if not isinstance(content,list): continue
                for part in content:
                    if isinstance(part,dict) and part.get("type")=="text" and isinstance(part.get("text"),str):
                        parts.append(part["text"])
            result="".join(parts).strip()
        else:
            choices=data.get("choices")
            if isinstance(choices,list) and choices and isinstance(choices[0],dict) and choices[0].get("finish_reason")=="length":
                raise _content_error(OUTPUT_LIMIT_MESSAGE)
            message=choices[0].get("message") if isinstance(choices,list) and choices and isinstance(choices[0],dict) else None
            result=message.get("content","").strip() if isinstance(message,dict) and isinstance(message.get("content"),str) else ""
        if not result: raise _content_error("Gemini response did not contain text; no retry")
        return result
    raise GeminiInvocationError("Gemini bounded 503 recovery exhausted; no checkpoint write")
def _check_synthetic_translation(text:str):
    if any(x not in text for x in ("dal basso","mai","motion capture")): raise GeminiInvocationError("Gemini synthetic VFX quality gate failed; no translation was published")
    if any(term in text for term in ("illuminata dall'alto","illuminato dall'alto","illuminata dall’alto","illuminato dall’alto")): raise GeminiInvocationError("Gemini synthetic direction check failed; no translation was published")
    if "2,4" not in text and "2.4" not in text: raise GeminiInvocationError("Gemini synthetic number check failed; no translation was published")
def probe_gemini(*,environ:dict[str,str]|None=None,opener:Callable=urllib.request.urlopen):
    source=("Translate the following English VFX passage into natural, precise Italian. Return only a JSON object with one string field named translation. Preserve every fact, direction, negation, number and established VFX term. Keep the term motion capture in English.\n\n"
    "The miniature was illuminated from below, not from above. The wire rig was never painted out on the original negative. The facial performance was hand-keyed; no motion capture was used. The camera move lasted 2.4 seconds.")
    raw=run_gemini_prompt(source,environ=environ,opener=opener,timeout=90)
    try: translated=json.loads(raw)
    except json.JSONDecodeError: raise GeminiInvocationError("Gemini synthetic translation was not valid JSON; no retry") from None
    if not isinstance(translated,dict) or not isinstance(translated.get("translation"),str): raise GeminiInvocationError("Gemini synthetic translation schema was invalid; no retry")
    _check_synthetic_translation(translated["translation"].casefold())
    from translation_self_review import iteratively_self_review
    candidate=json.dumps({"translation":translated["translation"]},ensure_ascii=False)
    reviewed=iteratively_self_review(source,candidate,lambda prompt:run_gemini_prompt(prompt,environ=environ,opener=opener,timeout=90,response_schema=REVIEW_RESPONSE_SCHEMA))
    try: final=json.loads(reviewed)["translation"].casefold()
    except (TypeError,KeyError,json.JSONDecodeError): raise GeminiInvocationError("Gemini synthetic review returned an invalid structure; no retry") from None
    _check_synthetic_translation(final)
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe",action="store_true",required=True,help="synthetic VFX translation/review; no repository reads or writes")
    parser.parse_args(); probe_gemini()
    print(json.dumps({"probe":"success","model":MODEL,"api":"interactions","requests":_REQUEST_COUNT,"repository_writes":False}))
