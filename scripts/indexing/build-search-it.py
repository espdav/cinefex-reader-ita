#!/usr/bin/env python3
"""Build a separate Italian full-text index from translated page JSON.

Usage: python3 scripts/indexing/build-search-it.py [repo root] [--issue N]

Every run rebuilds the complete index, including partial translations. --issue N
asserts that the issue is represented; it does not create a partial index.
English files supply only page refs/labels, dates, covers and ad metadata.
English page text is never indexed.
"""
from __future__ import annotations
import argparse, json, re, unicodedata
from collections import defaultdict
from pathlib import Path

STOP = set("""the a an and or of to in on at by for with from as is was were be been are it its this that these those
he she they his her their we our you your i me my not no but so if then than there here which who whom what when where
how all any each also into over out up down about after before more most such only own same can could would should will
just very had has have do did does one two il lo la i gli le un uno una di del dello della dei degli delle al allo alla ai agli alle da dal dallo dalla dai dagli dalle in nel nello nella nei negli nelle su sul sullo sulla sui sugli sulle con per tra fra che chi cui non si è e o ma come più meno anche questo questa questi queste quello quella quelli quelle sono era essere avere ha hanno ho hai io tu noi voi loro mi ti ci vi ne""".split())
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"

def read_json(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def registered(path, key):
    body = Path(path).read_text(encoding="utf-8")
    m = re.search(r"CinefexSearchData\\.register\\(\\s*(['\\\"])"+re.escape(key)+r"\\1\\s*,\\s*(\\{.*\\})\\s*\\);?\\s*$", body, re.S)
    if not m: raise ValueError(f"Invalid registered data: {path}")
    return json.loads(m.group(2))

def b36(n):
    if n < 0: raise ValueError("negative posting delta")
    if n == 0: return "0"
    out = ""
    while n:
        n, r = divmod(n, 36); out = ALPHABET[r] + out
    return out

def words(value):
    folded = "".join(c for c in unicodedata.normalize("NFKD", value.lower()) if not unicodedata.combining(c))
    folded = folded.replace("'", "").replace("’", "")
    return {w for w in re.findall(r"[a-z0-9]+", folded) if len(w)>1 and w not in STOP}

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,separators=(",",":"))+"\\n",encoding="utf-8")

def build(root, selected_issue=None):
    manifest=read_json(root/"content/it/manifest.json")
    search=root/"assets/data/search"; out=search/"it"
    meta=registered(search/"meta.js","meta")
    postings=defaultdict(list); issue_meta={}; indexed_pages=0; selected=[]
    for issue_text,entry in sorted(manifest.get("issues",{}).items(),key=lambda x:int(x[0])):
        issue=int(issue_text); refs=entry.get("translated_pages",[])
        if not refs: continue
        if len(refs)!=len(set(map(str,refs))): raise ValueError(f"Duplicate page IDs in issue {issue}")
        source=registered(search/f"text/{issue}.js",f"text/{issue}")
        rows=source.get("pages",[])
        by_ref={str(row[0]):(i,row) for i,row in enumerate(rows)}
        if len(by_ref)!=len(rows): raise ValueError(f"Duplicate source refs in issue {issue}")
        indexed=[]
        for ref in sorted(map(str,refs),key=int):
            if ref not in by_ref: raise ValueError(f"Missing source page map: {issue}/{ref}")
            index,source_row=by_ref[ref]
            path=root/"content/it/issues"/str(issue)/"pages"/f"{int(ref):03d}.json"
            if not path.is_file(): raise FileNotFoundError(path)
            rec=read_json(path)
            if str(rec.get("issue"))!=str(issue) or str(rec.get("page"))!=ref: raise ValueError(f"Identity mismatch: {path}")
            body=rec.get("translation")
            if not isinstance(body,str) or not body.strip(): raise ValueError(f"Empty translation: {path}")
            captions=rec.get("captions",[])
            if not isinstance(captions,list) or any(not isinstance(c,str) for c in captions): raise ValueError(f"Invalid captions: {path}")
            text=" ".join([body,*[c for c in captions if c.strip()]]).strip()
            indexed.append([index,ref,rec.get("heading") or source_row[1],text])
            key=issue*1000+index
            for word in sorted(words(text)): postings[word].append(key)
            indexed_pages+=1
        data=meta.get("issues",{}).get(str(issue))
        if not data: raise ValueError(f"Missing issue metadata: {issue}")
        issue_meta[str(issue)]={"date":source.get("date") or data[0],"cover":data[1],"ads":data[2],"translated_pages":len(indexed)}
        write(out/"text"/f"{issue}.json",{"issue":issue,"date":issue_meta[str(issue)]["date"],"pages":indexed})
        selected.append(issue)
    if selected_issue is not None and selected_issue not in selected: raise ValueError(f"Issue {selected_issue} has no translated pages")
    for path in (out/"text").glob("*.json"):
        if path.stem not in issue_meta: path.unlink()
    shards=defaultdict(dict)
    for word,keys in sorted(postings.items()):
        prev=0; encoded=[]
        for key in sorted(set(keys)): encoded.append(b36(key-prev)); prev=key
        shards[word[:2]][word]=",".join(encoded)
    for shard,table in sorted(shards.items()): write(out/"words"/f"{shard}.json",table)
    for path in (out/"words").glob("*.json"):
        if path.stem not in shards: path.unlink()
    write(out/"meta.json",{"version":1,"locale":manifest.get("locale","it-IT"),"issues":issue_meta,"shards":sorted(shards),"issue_count":len(selected),"page_count":indexed_pages,"word_count":len(postings)})
    size=sum(p.stat().st_size for p in out.rglob("*.json"))
    print(f"Italian index: {len(selected)} issues, {indexed_pages} pages, {len(postings)} words, {len(shards)} shards, {size/1e6:.2f} MB")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",nargs="?",type=Path,default=None)
    parser.add_argument("--issue",type=int,help="assert issue is included in complete rebuild")
    args=parser.parse_args()
    root=args.root.resolve() if args.root else Path(__file__).resolve().parents[2]
    build(root,args.issue)

if __name__=="__main__": main()
