"""Publish translated title choices in a GitHub Actions run summary."""
from __future__ import annotations
import argparse,json
from pathlib import Path

_LABELS={"storia":"Storia","articolo":"Articolo","correlata":"Voce correlata"}

def _cell(value:str)->str:
    return value.replace("\\","\\\\").replace("|","\\|").replace("\r"," ").replace("\n"," ").strip()

def render_title_summary(report:dict)->str:
    if not isinstance(report,dict) or isinstance(report.get("candidate_issue"),bool) or not isinstance(report.get("candidate_issue"),int) or report["candidate_issue"]<1:
        raise ValueError("Invalid translation report issue")
    titles=report.get("title_translations")
    if not isinstance(titles,list) or not titles:
        raise ValueError("Translation report has no title translations")
    rows=[]
    for item in titles:
        if not isinstance(item,dict) or item.get("type") not in _LABELS:
            raise ValueError("Invalid title translation item")
        original=item.get("original"); italian=item.get("italiano")
        if not isinstance(original,str) or not original.strip() or not isinstance(italian,str) or not italian.strip():
            raise ValueError("Title translations must contain non-empty source and Italian values")
        rows.append(f"| {_LABELS[item['type']]} | {_cell(original)} | {_cell(italian)} |")
    issue=report["candidate_issue"]
    return "\n".join([
        f"## Titoli tradotti — Cinefex {issue}",
        "",
        "| Categoria | Titolo originale | Titolo italiano |",
        "|---|---|---|",
        *rows,
        "",
    ])

def append_title_summary(report_path:Path,output_path:Path)->None:
    try: report=json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ValueError(f"Invalid translation report: {exc}") from exc
    summary=render_title_summary(report)
    with output_path.open("a",encoding="utf-8",newline="") as stream:
        stream.write(summary)

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try: append_title_summary(args.report,args.output)
    except (OSError,ValueError) as exc: parser.exit(2,f"{exc}\n")
    return 0
if __name__=="__main__": raise SystemExit(main())
