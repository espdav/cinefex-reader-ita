#!/usr/bin/env python3
"""Synthetic-only CPU evaluation for Hy-MT3; no repository editorial text is read."""
import argparse, json, re, subprocess, time, urllib.request
from pathlib import Path
from threading import Event, Thread

SOURCE = """The effects team photographed a 1:24-scale miniature on a motion-control stage. One pass showed the miniature illuminated from below, not from above. Optical compositing combined the passes. A 2.4-metre wire rig was removed frame by frame; the wire itself was never painted out on the original negative. The character animation used 12 seconds of motion capture (mocap), but the facial performance was hand-keyed. The final shot preserved the actor's eyeline, the 180-degree screen direction, and the 24 fps cadence. Supervisor Elena Rossi said, 'Every layer obeys the same camera geometry.'"""
PROMPT = """Translate this VFX editorial passage into Italian. Preserve every fact, negation, direction, number, name, measurement, technical term and quotation. Do not summarize or add information. Keep mocap, motion capture, motion-control, compositing in English. Return only the translation.\n\nSOURCE:\n""" + SOURCE

def monitor(pid, stop, stats):
    while not stop.wait(.5):
        try:
            n=subprocess.check_output(["ps","-o","rss=","-p",str(pid)],text=True).strip()
            if n: stats["rss"]=max(stats.get("rss",0),int(n))
        except Exception: pass

def checks(text):
    t=text.casefold().replace("’","'")
    c={
      "below_not_above": bool(re.search(r"\bdal basso\b|\bdalla parte inferiore\b",t)) and not bool(re.search(r"\bdall['']alto\b",t)),
      "negation_and_never": bool(re.search(r"\bnon\b",t)) and bool(re.search(r"\bmai\b",t)),
      "hand_keyed": bool(re.search(r"\ba mano\b|\bmanualmente\b",t)),
      "terms_missing":[x for x in ["mocap","motion capture","motion-control","compositing","elena rossi"] if x not in t],
      "numbers_missing":[x for x in ["1:24","180"] if x not in t],
      "measurement":bool(re.search(r"\b2[,.]4\b",t)),
      "fps":bool(re.search(r"\b24\s*fps\b|\b24\s*fotogrammi",t)),
    }
    c["critical_checks_pass"]=c["below_not_above"] and c["negation_and_never"] and c["hand_keyed"] and not c["terms_missing"] and not c["numbers_missing"] and c["measurement"] and c["fps"]
    return c

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--endpoint",default="http://127.0.0.1:8080")
    p.add_argument("--output",required=True); p.add_argument("--model-label",required=True); p.add_argument("--server-pid",type=int,required=True)
    a=p.parse_args()
    payload={"model":a.model_label,"messages":[{"role":"user","content":PROMPT}],"temperature":.2,"top_p":.6,"top_k":20,"repeat_penalty":1.05,"max_tokens":2048,"stream":False}
    req=urllib.request.Request(a.endpoint.rstrip("/")+"/v1/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    stats={}; stop=Event(); th=Thread(target=monitor,args=(a.server_pid,stop,stats),daemon=True); th.start()
    start=time.perf_counter()
    try:
        with urllib.request.urlopen(req,timeout=900) as r: result=json.loads(r.read().decode())
    finally:
        elapsed=time.perf_counter()-start; stop.set(); th.join(timeout=2)
    choices=result.get("choices") or []
    if not choices: raise RuntimeError("No completion")
    translation=choices[0].get("message",{}).get("content","").strip()
    if not translation: raise RuntimeError("Empty completion")
    tokens=int((result.get("usage") or {}).get("completion_tokens") or 0)
    report={"model":a.model_label,"seconds":round(elapsed,2),"tokens":tokens,"tokens_per_second":round(tokens/elapsed,2) if tokens else None,"max_rss_mb":round(stats.get("rss",0)/1024,1),"checks":checks(translation),"synthetic_translation":translation}
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="synthetic_translation"},ensure_ascii=False))
if __name__=="__main__": main()
