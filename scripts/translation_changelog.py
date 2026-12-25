#!/usr/bin/env python3
"""Prepend one translation event using a runner clock verified as NTP-synchronized."""
from __future__ import annotations
import argparse,json,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from zoneinfo import ZoneInfo

INTRO=("# CHANGELOG — Registro operativo per agenti\n\n"
"Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.")
MONTHS={1:"gennaio",2:"febbraio",3:"marzo",4:"aprile",5:"maggio",6:"giugno",7:"luglio",8:"agosto",9:"settembre",10:"ottobre",11:"novembre",12:"dicembre"}
REVERSE={value:key for key,value in MONTHS.items()}
PATTERN=re.compile(r"^- \*\*(\d{1,2}) ([a-zà]+) (\d{4}) alle ore (\d{2}:\d{2}) (CET|CEST):")

def synchronized_now(runner=None,now=None):
    runner = runner or subprocess.run
    try:
        result=runner(["timedatectl","show","-p","NTPSynchronized","--value"],capture_output=True,text=True,check=True)
    except (OSError,subprocess.CalledProcessError) as exc:
        raise RuntimeError("Cannot verify runner clock synchronization; refusing CHANGELOG write") from exc
    if result.stdout.strip().lower()!="yes":
        raise RuntimeError("Runner clock is not NTP-synchronized; refusing CHANGELOG write")
    value=(now or datetime.now(timezone.utc)).astimezone(ZoneInfo("Europe/Rome"))
    if value.tzname() not in ("CET","CEST"): raise RuntimeError("Unexpected Europe/Rome timezone abbreviation")
    return value

def _parse_entry_time(line):
    match=PATTERN.match(line)
    if not match: raise ValueError("Latest CHANGELOG entry has no verifiable timestamp")
    day,month,year,hour,zone=match.groups()
    if month not in REVERSE: raise ValueError("Latest CHANGELOG entry has an unknown Italian month")
    parsed=datetime.strptime(f"{day} {REVERSE[month]} {year} {hour}","%d %m %Y %H:%M")
    return parsed.replace(tzinfo=ZoneInfo("Europe/Rome"))

def prepend_entry(content:str,report:dict,when:datetime)->str:
    if not content.startswith(INTRO): raise ValueError("CHANGELOG permanent heading/introduction mismatch")
    if report.get("writes_performed") is not True or report.get("candidate_issue") is None:
        raise ValueError("Only a committed translation result can be recorded")
    rest=content[len(INTRO):].lstrip("\n")
    first=rest.splitlines()[0] if rest else ""
    if first.startswith("- **"):
        previous=_parse_entry_time(first)
        if when<=previous: raise ValueError("Verified runner timestamp is not newer than the latest CHANGELOG entry")
    issue=int(report["candidate_issue"]); pages=int(report.get("new_page_count",0)); updated=int(report.get("updated_page_count",0)); footer_repairs=int(report.get("footer_repair_count",0)); stories=int(report.get("story_count",0)); articles=int(report.get("article_title_new_count",0)); related=int(report.get("related_new_count",0)); footer_migrations=int(report.get("legacy_footer_migration_count",0))
    stamp=f"{when.day} {MONTHS[when.month]} {when.year} alle ore {when:%H:%M} {when.tzname()}"
    pairs=report.get("title_translations",[])
    if not isinstance(pairs,list): raise ValueError("Invalid title translation report")
    if any(not isinstance(item,dict) or not isinstance(item.get("original"),str) or not isinstance(item.get("italiano"),str)
           for item in pairs): raise ValueError("Invalid title translation pair")
    detail="; ".join(f"{item['type']}: {item['original']} → {item['italiano']}" for item in pairs)
    action="Revisione editoriale retroattiva" if report.get("retroactive_review") else "Produzione traduttiva"
    entry=(f"- **{stamp}:** {action} dell'issue {issue} registrata: {pages} nuove pagine e "
           f"{updated} record preesistenti integrati ({footer_repairs} footer ripristinati; {footer_migrations} footer legacy separati); "
           f"{stories} titoli storia, {articles} titoli articolo e {related} voci correlate verificati strutturalmente; manifest aggiornato con "
           "`translation_complete: true` e " +
           ("`verified: true` conservato." if report.get("verified_after_commit") is True else "`verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader.") +
           " La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo.")
    if detail: entry += " Titoli (originale → italiano): " + detail + "."
    return INTRO+"\n\n"+entry+("\n\n"+rest if rest else "\n")

def update_changelog(path:Path,report_path:Path)->str:
    report=json.loads(report_path.read_text(encoding="utf-8"))
    when=synchronized_now()
    content=path.read_text(encoding="utf-8")
    updated=prepend_entry(content,report,when)
    path.write_text(updated,encoding="utf-8")
    return updated

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--changelog",type=Path,default=Path(__file__).resolve().parents[1]/"CHANGELOG.md")
    args=parser.parse_args()
    try: update_changelog(args.changelog,args.report)
    except (OSError,ValueError,RuntimeError,json.JSONDecodeError) as exc:
        print(f"CHANGELOG update blocked: {exc}")
        return 2
    print("CHANGELOG updated with verified Europe/Rome runner time.")
    return 0
if __name__=="__main__": raise SystemExit(main())
