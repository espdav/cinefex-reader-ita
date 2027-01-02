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
PATTERN=re.compile(r"^- \*\*(\d{1,2}) ([a-zà]+) (\d{4}) alle ore (\d{2}:\d{2}(?::\d{2})?) (CET|CEST):")  # Agents also write the seconds.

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
    parsed=datetime.strptime(f"{day} {REVERSE[month]} {year} {hour if hour.count(':')==2 else hour+':00'}","%d %m %Y %H:%M:%S")
    return parsed.replace(tzinfo=ZoneInfo("Europe/Rome"))

def _place(rest:str,when:datetime)->int:
    """Where an event of `when` belongs. An entry whose time cannot be read never blocks: the new one goes above it."""
    at=0
    for line in re.finditer(r"^- \*\*.*$",rest,re.M):
        try: later=_parse_entry_time(line.group())>when
        except ValueError: later=False
        if not later: return line.start() if at else 0
        following=re.search(r"^(?:- \*\*|#)",rest[line.end():],re.M)
        at=line.end()+following.start() if following else len(rest)
        if following and rest[at]=="#": return at
    return at

def prepend_entry(content:str,report:dict,when:datetime,completed_rd:list[str]|None=None)->str:
    if not content.startswith(INTRO): raise ValueError("CHANGELOG permanent heading/introduction mismatch")
    if report.get("writes_performed") is not True or report.get("candidate_issue") is None:
        raise ValueError("Only a committed translation result can be recorded")
    rest=content[len(INTRO):].lstrip("\n")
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
           f"{stories} titoli storia, {articles} titoli articolo e {related} voci correlate verificati strutturalmente; manifest aggiornato con " +
           ("`translation_complete: false`, in sospeso dopo troppi tentativi "+" e ".join([*(["le pagine "+", ".join(sorted(report["pending_pages"]))] if report.get("pending_pages") else []),*(["i titoli"] if report.get("pending_titles") else [])])+", e " if report.get("pending_pages") or report.get("pending_titles") else "`translation_complete: true` e ") +
           ("`verified: true` conservato." if report.get("verified_after_commit") is True else "`verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader.") +
           " La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo.")
    if detail: entry += " Titoli (originale → italiano): " + detail + "."
    if "RD-05" in (completed_rd or []):
        entry += " Completata RD-05: rimossa dalla ROADMAP e ritirata nel registro; RD-07 (fascicoli 11–172) è stata attivata automaticamente."
    if "RD-07" in (completed_rd or []):
        entry += " Completata RD-07: rimossa dalla ROADMAP e ritirata nel registro; la sequenza 3–172 è conclusa e resta la retro-review degli issue 1–2 prevista da RL-10."
    at=_place(rest,when); before,after=rest[:at].rstrip("\n"),rest[at:]
    return INTRO+"\n\n"+(before+"\n\n" if before else "")+entry+("\n\n"+after if after else "\n")


def _extract_rd_section(roadmap: str, code: str) -> tuple[str, str]:
    lines = roadmap.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith(f"### {code} ·")), None)
    if start is None:
        raise ValueError(f"ROADMAP is missing active section {code}")
    end = start + 1
    while end < len(lines) and not lines[end].startswith("### RD-") and not lines[end].startswith("## "):
        end += 1
    section = "\n".join(lines[start:end]).strip()
    remainder = "\n".join(lines[:start] + lines[end:])
    return section, remainder


def _registry_set(roadmap: str, code: str, status: str) -> str:
    registry_at = roadmap.index("## Registro permanente")
    before, registry = roadmap[:registry_at], roadmap[registry_at:]
    pattern = re.compile(rf"^(\| {re.escape(code)} \| )(ATTIVO|RITIRATO)( \|)$", re.M)
    updated, count = pattern.subn(rf"\g<1>{status}\g<3>", registry, count=1)
    if count != 1:
        raise ValueError(f"ROADMAP registry entry {code} is missing or duplicated")
    return before + updated


def _remove_summary_row(roadmap: str, code: str) -> str:
    lines = roadmap.splitlines()
    table_end = next((i for i, line in enumerate(lines) if line == "## ADESSO"), len(lines))
    before, after = lines[:table_end], lines[table_end:]
    filtered = [line for line in before if not line.startswith(f"| {code} |")]
    if len(filtered) == len(before):
        raise ValueError(f"ROADMAP summary row {code} is missing")
    return "\n".join(filtered + after)


def _promote_summary_row(roadmap: str, code: str) -> str:
    lines = roadmap.splitlines()
    row_index = next((i for i, line in enumerate(lines) if line.startswith(f"| {code} |")), None)
    if row_index is None:
        raise ValueError(f"ROADMAP summary row {code} is missing")
    parts = lines[row_index].split("|")
    if len(parts) < 5:
        raise ValueError(f"ROADMAP summary row {code} has an invalid shape")
    parts[3] = " IN CORSO "
    row = "|".join(parts)
    lines.pop(row_index)
    anchor = next((i for i, line in enumerate(lines) if line.startswith("| RD-14 |")), None)
    if anchor is None:
        raise ValueError("ROADMAP summary row RD-14 is missing")
    lines.insert(anchor + 1, row)
    return "\n".join(lines)


def _close_rd(roadmap: str, code: str, next_code: str | None) -> str:
    _, roadmap = _extract_rd_section(roadmap, code)
    roadmap = _remove_summary_row(roadmap, code)
    roadmap = _registry_set(roadmap, code, "RITIRATO")
    if next_code:
        section, roadmap = _extract_rd_section(roadmap, next_code)
        section = re.sub(r"\*\*Stato:\*\* DA FARE", "**Stato:** IN CORSO", section, count=1)
        if "**Stato:** IN CORSO" not in section:
            raise ValueError(f"Cannot activate next roadmap task {next_code}")
        marker = "\n## PROSSIMO"
        at = roadmap.find(marker)
        if at < 0:
            raise ValueError("ROADMAP has no PROSSIMO section")
        roadmap = roadmap[:at] + "\n\n" + section + "\n" + roadmap[at:]
        roadmap = _promote_summary_row(roadmap, next_code)
    return re.sub(r"\n{3,}", "\n\n", roadmap).rstrip() + "\n"


def transition_completed_translation_rd(roadmap: str, manifest: dict) -> tuple[str, list[str]]:
    """Close translation roadmap milestones only when every issue in the range is certified, or complete except for the pages set aside."""
    completed = []
    milestones = (("RD-05", 4, 10, "RD-07"), ("RD-07", 11, 172, None))
    for code, first, last, next_code in milestones:
        registry = roadmap.split("## Registro permanente", 1)[-1]
        if not re.search(rf"^\| {code} \| ATTIVO \|$", registry, re.M):
            continue
        section, _ = _extract_rd_section(roadmap, code)
        if not re.search(r"\*\*Stato:\*\* IN CORSO", section):
            continue
        issues = manifest.get("issues", {})
        if all(isinstance(issues.get(str(n)), dict) and (issues[str(n)].get("translation_complete") is True or issues[str(n)].get("pending_pages") or issues[str(n)].get("pending_titles"))
               for n in range(first, last + 1)):
            roadmap = _close_rd(roadmap, code, next_code)
            completed.append(code)
    return roadmap, completed


def update_changelog(path:Path,report_path:Path)->list[str]:
    """Update both documents and return what could not be written: a reviewed issue is published in any case."""
    problems=[]
    report=json.loads(report_path.read_text(encoding="utf-8"))
    content=path.read_text(encoding="utf-8")
    root=path.resolve().parent
    roadmap_path=root/"ROADMAP.md"
    manifest_path=root/"content/it/manifest.json"
    roadmap=roadmap_path.read_text(encoding="utf-8")
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    updated_roadmap,completed_rd=roadmap,[]
    try: updated_roadmap,completed_rd=transition_completed_translation_rd(roadmap,manifest)
    except ValueError as exc: problems.append(f"ROADMAP not updated: {exc}")
    # The next phase depends on the ROADMAP, not on the entry: it is written even when the clock cannot be verified.
    if updated_roadmap != roadmap: roadmap_path.write_text(updated_roadmap,encoding="utf-8")
    try: path.write_text(prepend_entry(content,report,synchronized_now(),completed_rd),encoding="utf-8")
    except (ValueError,RuntimeError) as exc: problems.append(f"CHANGELOG entry not written: {exc}")
    return problems

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--changelog",type=Path,default=Path(__file__).resolve().parents[1]/"CHANGELOG.md")
    args=parser.parse_args()
    try: problems=update_changelog(args.changelog,args.report)
    except (OSError,ValueError,KeyError) as exc: problems=[f"Documents not updated: {exc}"]
    for problem in problems: print(f"::warning::{problem}")
    if not problems: print("CHANGELOG updated with verified Europe/Rome runner time.")
    return 0
if __name__=="__main__": raise SystemExit(main())
