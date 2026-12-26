#!/usr/bin/env python3
"""Persist and honor safe, quota-aware cooldowns after Gemini HTTP 429 responses."""
from __future__ import annotations
import argparse,email.utils,json,os,re
from datetime import datetime,timedelta,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
COOLDOWN_FILENAME="quota-cooldown.json"
FALLBACK_SECONDS=3600
SAFETY_SECONDS=30
MAX_LOCAL_BACKOFF_SECONDS=11*3600
# The longest free quota is daily: a farther date in an answer is an error and must not stop the agent for days.
MAX_COOLDOWN_SECONDS=26*3600
def _parse_duration(value):
    if not isinstance(value,str): return None
    match=re.fullmatch(r"\s*(\d+(?:\.\d+)?)s\s*",value)
    return float(match.group(1)) if match else None
def _safe_label(value):
    if not isinstance(value,str): return None
    value=re.sub(r"[^A-Za-z0-9_./:-]","",value)[:180]
    return value or None
def _error_details(body):
    try: payload=json.loads(body.decode("utf-8") if isinstance(body,bytes) else body)
    except (UnicodeDecodeError,TypeError,json.JSONDecodeError): return {},[],None
    error=payload.get("error",{}) if isinstance(payload,dict) else {}
    details=error.get("details",[]) if isinstance(error,dict) else []
    metadata={};violations=[];retry_delay=None
    for detail in details if isinstance(details,list) else []:
        if not isinstance(detail,dict): continue
        kind=detail.get("@type","")
        if kind.endswith("ErrorInfo"): metadata.update(detail.get("metadata",{}) if isinstance(detail.get("metadata"),dict) else {})
        elif kind.endswith("QuotaFailure"):
            values=detail.get("violations",[])
            if isinstance(values,list): violations.extend(x for x in values if isinstance(x,dict))
        elif kind.endswith("RetryInfo"): retry_delay=_parse_duration(detail.get("retryDelay"))
    for violation in violations:
        for source_key,target_key in (("quotaId","quotaId"),("quotaMetric","quotaMetric"),("description","quotaDescription")):
            if violation.get(source_key) and target_key not in metadata:
                metadata[target_key]=violation[source_key]
    return metadata,violations,retry_delay
def calculate_cooldown(body=b"",headers=None,now=None,consecutive_429_count=1):
    now=(now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    metadata,violations,retry_delay=_error_details(body)
    headers=headers or {};retry_after=None
    try: raw=headers.get("Retry-After")
    except AttributeError: raw=None
    if isinstance(raw,str):
        try: retry_after=max(0.0,float(raw.strip()))
        except ValueError:
            try:
                parsed=email.utils.parsedate_to_datetime(raw)
                if parsed.tzinfo is None: parsed=parsed.replace(tzinfo=timezone.utc)
                retry_after=max(0.0,(parsed.astimezone(timezone.utc)-now).total_seconds())
            except (TypeError,ValueError,OverflowError): retry_after=None
    quota_id=str(metadata.get("quotaId",""));metric=str(metadata.get("quotaMetric",""))
    quota_description=str(metadata.get("quotaDescription","")).casefold()
    daily=("perday" in quota_id.casefold() or "rpd" in quota_id.casefold()
           or "requests_per_day" in metric.casefold() or "daily" in quota_description
           or "per day" in quota_description)
    reset_at=None
    raw_reset=metadata.get("quotaResetTimeStamp") or metadata.get("quotaResetTimestamp")
    if isinstance(raw_reset,str):
        try: reset_at=datetime.fromisoformat(raw_reset.replace("Z","+00:00")).astimezone(timezone.utc)
        except ValueError: reset_at=None
    reset_delay=_parse_duration(metadata.get("quotaResetDelay"))
    if reset_at is None and reset_delay is not None: reset_at=now+timedelta(seconds=reset_delay)
    candidates=[];source=[]
    # Waits stated by Google are used as they are; only unclassified 429s grow.
    multiplier=2**max(0,min(int(consecutive_429_count)-1,10))
    if retry_delay is not None:
        candidates.append(now+timedelta(seconds=retry_delay+SAFETY_SECONDS));source.append("google.rpc.RetryInfo")
    if retry_after is not None:
        candidates.append(now+timedelta(seconds=retry_after+SAFETY_SECONDS));source.append("Retry-After")
    if daily:
        if reset_at is None:
            pacific=now.astimezone(ZoneInfo("America/Los_Angeles"))
            next_day=pacific.date()+timedelta(days=1)
            reset_at=datetime.combine(next_day,datetime.min.time(),tzinfo=ZoneInfo("America/Los_Angeles")).astimezone(timezone.utc)
        candidates.append(reset_at+timedelta(minutes=5));source.append("Pacific-midnight-RPD");category="RPD"
    elif candidates: category="RETRY_DELAY"
    else:
        fallback_seconds=min(FALLBACK_SECONDS*multiplier,MAX_LOCAL_BACKOFF_SECONDS)
        candidates.append(now+timedelta(seconds=fallback_seconds))
        source.append("exponential-fallback")
        category=f"FALLBACK_{fallback_seconds//3600}H"
    blocked_until=min(max(candidates),now+timedelta(seconds=MAX_COOLDOWN_SECONDS))
    return {"recorded_at_utc":now.isoformat().replace("+00:00","Z"),"blocked_until_utc":blocked_until.isoformat().replace("+00:00","Z"),
            "category":category,"retry_source":"+".join(source),"quota_id":_safe_label(quota_id),"quota_metric":_safe_label(metric)}
def record_cooldown(body,headers=None,directory=None,now=None):
    if not directory: return None
    root=Path(directory);root.mkdir(parents=True,exist_ok=True);target=root/COOLDOWN_FILENAME
    previous_count=0
    if target.exists():
        try:
            previous=json.loads(target.read_text(encoding="utf-8"))
            if str(previous.get("category","")).startswith("FALLBACK"):
                previous_count=max(0,int(previous.get("consecutive_429_count",0)))
        except (OSError,ValueError,TypeError,AttributeError,json.JSONDecodeError):
            previous_count=0
    count=previous_count+1
    payload=calculate_cooldown(body,headers,now,count)
    payload["consecutive_429_count"]=count
    temporary=target.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8");os.replace(temporary,target)
    return payload
def check_cooldown(directory=None,now=None):
    if not directory: return {"ready":True,"reason":"no checkpoint directory configured"}
    path=Path(directory)/COOLDOWN_FILENAME
    if not path.exists(): return {"ready":True,"reason":"no active cooldown"}
    now=(now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    try:
        data=json.loads(path.read_text(encoding="utf-8"))
        until=datetime.fromisoformat(data["blocked_until_utc"].replace("Z","+00:00")).astimezone(timezone.utc)
    except (OSError,KeyError,TypeError,ValueError,json.JSONDecodeError):
        payload=calculate_cooldown(b"",{},now)
        temporary=path.with_suffix(".tmp")
        temporary.write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")
        os.replace(temporary,path)
        return {"ready":False,"reason":"invalid cooldown checkpoint replaced with one-hour fail-closed cooldown"}
    if now<until: return {"ready":False,"reason":f"cooldown active until {until.isoformat()}","category":data.get("category","unknown")}
    # Keep the expired record: it holds the count for the next 429. A completed run clears it with the checkpoints.
    return {"ready":True,"reason":"cooldown expired"}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--check",action="store_true",required=True)
    parser.add_argument("--directory",type=Path,default=Path(os.environ["CINEFEX_CHECKPOINT_DIR"]) if os.environ.get("CINEFEX_CHECKPOINT_DIR") else None)
    args=parser.parse_args();result=check_cooldown(args.directory)
    print("ready="+("true" if result["ready"] else "false"));print("reason="+result["reason"]);return 0
if __name__=="__main__": raise SystemExit(main())
