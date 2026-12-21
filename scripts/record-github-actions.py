#!/usr/bin/env python3
"""Archive completed GitHub Pages workflow runs and link them to source commits."""
import io, json, os, re, urllib.request, zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=os.environ["GITHUB_REPOSITORY"]
TOKEN=os.environ["GH_TOKEN"]
API="https://api.github.com"
CHANGELOG=ROOT/"CHANGELOG.md"
LOG_DIR=ROOT/"ci-logs"
EVENT=os.environ.get("GITHUB_EVENT_NAME","")
EVENT_PATH=os.environ.get("GITHUB_EVENT_PATH","")
def api(path):
    req=urllib.request.Request(API+path,headers={"Authorization":"Bearer "+TOKEN,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"cinefex-ci-audit"})
    with urllib.request.urlopen(req,timeout=90) as r: return r.read()
def json_api(path): return json.loads(api(path).decode("utf-8"))
def dur(a,b):
    if not a or not b: return "n/d"
    try:
        seconds=max(0,int((datetime.fromisoformat(b.replace("Z","+00:00"))-datetime.fromisoformat(a.replace("Z","+00:00"))).total_seconds()))
        return f"{seconds//60}m {seconds%60}s"
    except Exception: return "n/d"
def run_ids():
    payload={}
    if EVENT_PATH and Path(EVENT_PATH).exists(): payload=json.loads(Path(EVENT_PATH).read_text(encoding="utf-8"))
    manual=payload.get("inputs",{}).get("run_ids","").strip()
    if manual: return sorted({int(x.strip()) for x in manual.split(",") if x.strip()})
    selected=[]
    if EVENT=="workflow_run":
        r=payload.get("workflow_run",{})
        if r.get("id"): selected.append(int(r["id"]))
    data=json_api(f"/repos/{REPO}/actions/runs?branch=main&per_page=100")
    selected.extend(int(r["id"]) for r in data.get("workflow_runs",[])
        if r.get("status")=="completed" and r.get("head_branch")=="main"
        and r.get("name")!="Record GitHub Actions outcomes")
    return sorted(set(selected))
def file_summary(commit):
    return [f"- {x.get('filename')} — {x.get('status')}; +{x.get('additions',0)}/-{x.get('deletions',0)} righe" for x in commit.get("files",[])] or ["- Elenco file non disponibile nell'API GitHub."]
def report_logs(run,jobs):
    run_id=int(run["id"]); attempt=int(run.get("run_attempt",1))
    path=(f"/repos/{REPO}/actions/runs/{run_id}/attempts/{attempt}/logs" if attempt>1 else f"/repos/{REPO}/actions/runs/{run_id}/logs")
    try: z=zipfile.ZipFile(io.BytesIO(api(path)))
    except Exception as e: return f"Download dei log non riuscito: {type(e).__name__}: {e}"
    sections=[]
    for name in z.namelist():
        if not name.endswith(".txt"): continue
        lines=z.read(name).decode("utf-8",errors="replace").splitlines()
        hits=[i for i,x in enumerate(lines) if "##[error]" in x or re.search(r"(?i)\b(error:|exception|traceback|failed|fatal)\b",x)]
        if not hits: continue
        keep=set()
        for i in hits: keep.update(range(max(0,i-2),min(len(lines),i+4)))
        excerpt="\n".join(f"{i+1}: {lines[i]}" for i in sorted(keep))
        sections.extend([f"### {name}","<pre>",excerpt[:16000].replace("</pre>",""),"</pre>",""])
    if sections: return "## Estratti diagnostici dai log\n\n"+"\n".join(sections)
    if any(j.get("conclusion") in ("failure","cancelled","timed_out") for j in jobs): return "Archivio log scaricato; nessuna riga di errore standard estratta. Consultare il log integrale GitHub."
    return "Nessun errore rilevato nell'archivio log scaricato."
def process(run_id):
    run=json_api(f"/repos/{REPO}/actions/runs/{run_id}")
    if run.get("status")!="completed" or run.get("head_branch")!="main" or run.get("name")=="Record GitHub Actions outcomes": return False
    sha=run["head_sha"]; commit=json_api(f"/repos/{REPO}/commits/{sha}")
    jobs=json_api(f"/repos/{REPO}/actions/runs/{run_id}/jobs?per_page=100&filter=latest").get("jobs",[])
    attempt=int(run.get("run_attempt",1)); LOG_DIR.mkdir(parents=True,exist_ok=True)
    report=LOG_DIR/f"{run_id}-attempt-{attempt}.md"
    if report.exists(): return False
    message=commit.get("commit",{}).get("message") or run.get("head_commit",{}).get("message","n/d")
    lines=[f"# GitHub Actions — run {run_id}, tentativo {attempt}","","## Commit",f"- SHA completo: {sha}",f"- Messaggio: {message}",f"- Branch/evento: {run.get('head_branch')} / {run.get('event')}",f"- Workflow: {run.get('name')}",f"- Run: [#{run.get('run_number')}]({run.get('html_url')})",f"- Stato: {run.get('status')}",f"- Conclusione: **{run.get('conclusion')}**",f"- Avvio: {run.get('run_started_at')}",f"- Fine: {run.get('updated_at')}",f"- Durata: {dur(run.get('run_started_at'),run.get('updated_at'))}","","## File modificati",*file_summary(commit),"","## Job e step"]
    for job in jobs:
        lines.extend([f"### {job.get('name')}",f"- Esito: {job.get('conclusion') or job.get('status')}",f"- Durata: {dur(job.get('started_at'),job.get('completed_at'))}"])
        for step in job.get("steps",[]): lines.append(f"- Step {step.get('number')}: {step.get('name')} — {step.get('conclusion') or step.get('status')} ({dur(step.get('started_at'),step.get('completed_at'))})")
        lines.append("")
    lines.extend(["## Diagnostica",report_logs(run,jobs),"","## Log integrali",f"[Apri i log ufficiali GitHub Actions]({run.get('html_url')})"])
    report.write_text("\n".join(lines)+"\n",encoding="utf-8")
    text=CHANGELOG.read_text(encoding="utf-8")
    heading=f"### GitHub Actions — run {run_id}, tentativo {attempt}"
    failures=[f"{j.get('name')}: {s.get('name')} ({s.get('conclusion')})" for j in jobs for s in j.get("steps",[]) if s.get("conclusion") in ("failure","cancelled","timed_out")]
    summary=[heading,f"- **Esito:** {run.get('conclusion')}; [run #{run.get('run_number')}]({run.get('html_url')}), ID {run_id}.",f"- **Rapporto:** [{report.relative_to(ROOT).as_posix()}]({report.relative_to(ROOT).as_posix()}).","- **Step non superati:** "+("; ".join(failures)+"." if failures else "nessuno."),""]
    if heading not in text:
        match=re.search(rf"(?m)^\*\*Commit:\*\* {re.escape(sha)}\s*$",text)
        if match:
            nxt=re.search(r"(?m)^## ",text[match.end():]); end=match.end()+nxt.start() if nxt else len(text)
            text=text[:end].rstrip()+"\n\n"+"\n".join(summary)+text[end:]
        else:
            title=message.splitlines()[0]; body="\n".join(message.splitlines()[1:]).strip() or "Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche."
            date=run.get("created_at","")[:10]
            entry=[f"## {date} · {title}","",f"**Commit:** {sha}",f"**Perché:** {body}","","**File modificati**",*file_summary(commit),"",*summary]
            text=text.replace("## Registro per commit\n","## Registro per commit\n\n"+"\n".join(entry)+"\n",1)
        CHANGELOG.write_text(text,encoding="utf-8")
    print(f"Recorded run {run_id}: {run.get('conclusion')} / {sha}")
    return True
def main():
    changed=False
    for run_id in run_ids(): changed=process(run_id) or changed
    if not changed: print("No new completed runs.")
if __name__=="__main__": main()
