#!/usr/bin/env python3
"""Run the whole sequence of the translation agent on a temporary copy, with invented answers in place of Gemini.

No request leaves the computer and the repository is never written. The steps are those of translation-agent.yml, in the same
order, one simulated run after the other, and the answers include the faults seen in the real runs: malformed or missing answers,
technical terms translated, titles left in English, exhausted quotas, HTTP 503, interrupted connections.

  python scripts/simulate_translation_agent.py --first 11 --last 172

--worst is the decisive proof: every issue fails at every run, in six different ways that the agent does not know, and the sequence
must reach issue 172 all the same. It takes a few minutes. --scale multiplies how often the faults happen: with many more than the real ones a short simulation says as much as many long
ones. --quick reads each source once and leaves out the commits; the code of the agent that runs is the same."""
from __future__ import annotations
import argparse,contextlib,copy,functools,hashlib,io,json,os,random,re,shutil,subprocess,sys,tempfile,urllib.error
from datetime import datetime,timedelta,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# An issue that needs more runs than these without being concluded is a block: up to 10 attempts for a page, 5 for the titles, the quotas.
MAX_RUNS_PER_ISSUE=150


def copy_repository(target:Path,history:bool)->None:
    """Everything except the native sources, which are only read: they are linked."""
    def skip(directory,names):
        here=Path(directory).relative_to(ROOT).parts
        return [name for name in names if name in (".git","__pycache__","node_modules") or len(here)==2 and here[0]=="issues" and name=="assets"]
    shutil.copytree(ROOT,target,ignore=skip,symlinks=True)
    for assets in ROOT.glob("issues/*/assets"): (target/"issues"/assets.parent.name/"assets").symlink_to(assets)
    if not history: return
    for command in (["init","-q","-b","main"],["add","-A"],["-c","user.name=s","-c","user.email=s@localhost","commit","-q","-m","start"]):
        subprocess.run(["git",*command],cwd=target,check=True)


def prepare(target:Path,first:int)->None:
    """The issues before the first one become complete with one invented page, as if the agent had already translated them."""
    path=target/"content/it/manifest.json"; manifest=json.loads(path.read_text(encoding="utf-8"))
    for number in range(3,first):
        entry=manifest["issues"][str(number)]
        if entry["translation_complete"] or entry.get("pending_pages"): continue
        pages=target/"content/it/issues"/str(number)/"pages"
        if not any(pages.glob("*.json")) if pages.exists() else True:
            pages.mkdir(parents=True,exist_ok=True)
            (pages/"999.json").write_text(json.dumps({"issue":number,"page":"999","translation":"Prova"}),encoding="utf-8"); entry["translated_pages"]=["999"]
        entry.update(translation_complete=True,status="in_progress",verified=False)
    path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


class FakeGemini:
    """Answers as the Gemini API would, with faults that depend only on the seed and on the text."""
    def __init__(self,seed:int,scale:float):
        self.random=random.Random(seed); self.seed=seed; self.faults=scale>0; self.scale=scale; self.requests=0; self.kinds={}; self.run=0
    def chance(self,text:str,share:float)->bool:
        """Always the same outcome for the same text: these are the difficult texts, not the unlucky requests."""
        return self.faults and int(hashlib.sha256(f"{self.seed}{text}".encode()).hexdigest()[:8],16)/0xffffffff<min(share*self.scale,.5)
    def note(self,kind:str)->None: self.kinds[kind]=self.kinds.get(kind,0)+1
    def __call__(self,request,timeout=None):
        self.requests+=1; body=json.loads(request.data); prompt=body.get("input") or body["messages"][1]["content"]
        if self.faults:
            dice=self.random.random()/self.scale
            if dice<.0015:
                self.note("429"); detail={"error":{"details":[{"@type":"type.googleapis.com/google.rpc.QuotaFailure","violations":[{"quotaId":"GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]}]}}
                raise urllib.error.HTTPError(request.full_url,429,"quota",{},io.BytesIO(json.dumps(detail).encode()))
            if dice<.01: self.note("503"); raise urllib.error.HTTPError(request.full_url,503,"busy",{},io.BytesIO(b""))
            if dice<.0115: self.note("network"); raise urllib.error.URLError("reset")
            if dice<.013: self.note("500"); raise urllib.error.HTTPError(request.full_url,500,"error",{},io.BytesIO(b""))
            if dice<.016: self.note("output limit"); return self.wrap(body,None)
            if dice<.03: self.note("not JSON"); return self.wrap(body,"{\"pages\":[")
        return self.wrap(body,json.dumps(self.answer(prompt),ensure_ascii=False))
    @staticmethod
    def wrap(body,text):
        if "input" in body: payload={"status":"incomplete"} if text is None else {"status":"completed","steps":[{"type":"model_output","content":[{"type":"text","text":text}]}]}
        else: payload={"choices":[{"finish_reason":"length"}]} if text is None else {"choices":[{"finish_reason":"stop","message":{"content":text}}]}
        return io.BytesIO(json.dumps(payload).encode())
    def text(self,source:str,bad:bool=False)->str:
        from translation_prompt import VFX_TERMS,_count
        if not source.strip(): return ""
        terms=[term for term in VFX_TERMS for _ in range(_count(re.escape(term),source))]
        if re.search(r"blue[- ]?screen",source,re.I): terms.append("bluescreen")
        if re.search(r"green[- ]?screen",source,re.I): terms.append("greenscreen")
        for pattern,form in ((r"motion[- ]captur",'motion capture'),(r"motion[- ]control","motion control"),(r"matte[- ]painting","matte painting"),(r"matte[- ]painter","matte painter"),(r"wire[- ]removal","wire removal"),(r"render[- ]pass","render pass"),(r"chroma[- ]?key","chroma key")):
            terms+=[form]*(len(re.findall(pattern,source,re.I)))
        if bad: return "Una prova con lo schermo blu e con la cattura del movimento al posto dei termini richiesti."
        return "Questa è una prova di traduzione "+hashlib.sha256(source.encode()).hexdigest()[:6]+"".join(f", {term}" for term in terms)+"."
    def title(self,source:str,english:bool=False)->str:
        from translation_titles import official,works_in
        if english: return source
        if official(source): return official(source)
        works=[italian for _,italian in works_in(source,True)]+[italian for _,italian in works_in(source)]
        return " - ".join(dict.fromkeys(works+[self.text(source).rstrip(".").replace("Questa è una p","P")]))
    def answer(self,prompt:str):
        from translation_self_review import DIMENSIONS
        if "\n\nARTICOLO COMPLETO:\n" in prompt:
            if self.chance(prompt[-4000:],.03): self.note("article not readable"); return {"summary":""}
            return {"summary":"Sintesi","style":"tecnico","people":[],"works":[],"terms":[{"original":"model","italian":"modellino"}]}
        if "BLOCCHI CANDIDATI:\n" in prompt:
            blocks=json.loads(prompt.split("BLOCCHI CANDIDATI:\n",1)[1])
            return {"corrections":[] if self.chance(prompt[-3000:],.3) else [{"id":block["id"],"text":block["text"].rstrip(".")+", corretta."} for block in blocks[:1]]}
        if '"scores"' in prompt and ("OUTPUT CANDIDATO:\n" in prompt or "TESTO ITALIANO CANDIDATO:\n" in prompt):
            tail=prompt.rsplit("CANDIDATO:\n",1)[1]; blocks=json.JSONDecoder().raw_decode(tail)[0]
            good={"scores":{key:5 for key in DIMENSIONS},"critical_errors":[],"issues":[],"corrections":[]}
            if blocks and self.chance(blocks[0]["text"]+"first",.15) and "rivista" not in blocks[0]["text"]:
                self.note("correction"); return {**good,"scores":{**good["scores"],"fedelta_semantica_fattuale":3},"issues":["difetto"],"corrections":[{"id":blocks[0]["id"],"text":blocks[0]["text"].rstrip(".")+" rivista."}]}
            if blocks and self.chance(blocks[0]["text"]+"never",.02): self.note("finding without correction"); return {**good,"issues":["difetto"]}
            return good
        for key,share in (('"related_source_titles"',0),('"source_article_titles"',.06),('"source_titles"',.06)):
            if key in prompt:
                start=prompt.rindex('{"issue":'); sources=json.JSONDecoder().raw_decode(prompt[start:])[0][key.strip('"')]
                if share and self.chance(json.dumps(sources[:1]),share): self.note("title in English")
                return {"titles":[self.title(source,bool(share) and index==0 and self.chance(json.dumps(sources[:1]),share)) for index,source in enumerate(sources)]}
        source=json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1]); pages=[]
        for page in source["pages"]:
            bad=self.chance(f"{source['issue']}-{page['page']}",.008)
            if bad: self.note("technical term translated")
            pages.append({"page":page["page"],"heading":self.title(page["source_heading"]) if page["source_heading"] else "",
                          **{field:[self.text(value,bad) for value in page[field]] for field in ("paragraphs","captions","footers")}})
        return {"pages":pages}


class Simulation:
    def __init__(self,root:Path,seed:int,scale:float,quick:bool):
        sys.path.insert(0,str(root/"scripts")); os.chdir(root)
        import gemini_translation,translation_cooldown,translation_changelog,translation_executor,translation_pipeline,translation_agent,sync_translation_status
        self.root=root; self.gemini=gemini_translation; self.cooldown=translation_cooldown; self.changelog=translation_changelog
        self.executor=translation_executor; self.pipeline=translation_pipeline; self.agent=translation_agent; self.sync=sync_translation_status
        self.quick=quick; self.fake=FakeGemini(seed,scale); original=gemini_translation.run_gemini_prompt; ticks=iter(range(0,10**9,10))
        gemini_translation.run_gemini_prompt=lambda prompt,**options:original(prompt,opener=self.fake,sleep_fn=lambda seconds:None,clock=lambda:float(next(ticks)),**options)
        if quick:
            for name in ("extract_issue_native_sources","extract_issue_indexed_sources"):
                read=functools.lru_cache(maxsize=2)(getattr(translation_executor,name)); again=lambda *key,read=read:copy.deepcopy(read(*key))
                for module in (translation_executor,translation_pipeline): setattr(module,name,again)
            # Records are read again only when a file of that issue has changed: every write replaces a file, and dates its folder.
            for module in (translation_agent,sync_translation_status):
                known={}
                def records(base,issue,read=module.page_records,known=known,inner=module is translation_agent):
                    folder=(base/"content/it/issues" if inner else base/"issues")/str(issue)/"pages"
                    try: date=folder.stat().st_mtime_ns
                    except FileNotFoundError: return []
                    if known.get(issue,(None,))[0]!=date: known[issue]=(date,read(base,issue))
                    return list(known[issue][1])
                module.page_records=records
        self.now=datetime.now(timezone.utc)
        translation_changelog.synchronized_now=lambda runner=None,now=None:self.now.astimezone(translation_changelog.ZoneInfo("Europe/Rome"))
        self.checkpoints=Path(tempfile.mkdtemp(prefix="cinefex-checkpoints-",dir=root.parent)); self.report=root.parent/"report.json"
        os.environ.update(CINEFEX_CHECKPOINT_DIR=str(self.checkpoints),GEMINI_API_KEY="simulation",CINEFEX_TRANSLATION_LIVE_ENABLED="true",GEMINI_ZERO_COST_CONFIRMED="true",GEMINI_PRIVACY_CONFIRMED="true")
        workflow=(root/".github/workflows/translation-agent.yml").read_text(encoding="utf-8")
        self.verdict=re.sub(r"^ {10}","",re.search(r"<<'PY'\n(.*?)\n {10}PY\n",workflow,re.S).group(1),flags=re.M)
    def command(self,function,*arguments):
        """Runs a script as the workflow does: its exit code, standard output and standard error."""
        saved=sys.argv; sys.argv=["-",*arguments]; out,err=io.StringIO(),io.StringIO()
        try:
            with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
                try: code=function() or 0
                except SystemExit as exc: code=exc.code if isinstance(exc.code,int) else int(bool(exc.code))
        finally: sys.argv=saved
        return code,out.getvalue(),err.getvalue()
    def git(self,*arguments): return subprocess.run(["git",*arguments],cwd=self.root,check=True,capture_output=True,text=True).stdout
    def publish(self,issue:int,message:str)->None:
        if self.quick: return
        self.git("add","content/it","issues","assets/data","scripts/indexing/data","ROADMAP.md","CHANGELOG.md"); self.git("diff","--cached","--check")
        self.git("-c","user.name=s","-c","user.email=s@localhost","commit","-q","-m",message)
    def run(self)->dict:
        """One run of the workflow. `blocked` is a failure that no answer of the model has caused."""
        self.fake.run+=1; self.gemini._reset_rate_state_for_tests(); self.now+=timedelta(hours=1)
        if self.fake.faults and self.fake.random.random()<.01: self.fake.note("checkpoints lost"); shutil.rmtree(self.checkpoints); self.checkpoints.mkdir()
        cooldown=self.checkpoints/self.cooldown.COOLDOWN_FILENAME
        if cooldown.is_file(): cooldown.unlink(); return {"result":"waiting for the quota"}
        code,out,err=self.command(self.sync.main,"--write")
        if code: return {"result":"blocked","step":"manifest","error":(err+out)[-400:]}
        code,out,err=self.command(self.executor.main,"--execute"); error=None; published=False
        if code==0:
            self.report.write_text(out,encoding="utf-8"); output=self.root.parent/"output"; output.write_text("")
            code,_,err=self.command(lambda:exec(compile(self.verdict,"workflow","exec"),{"__name__":"__main__"}),str(self.report),str(output))
            if code: return {"result":"blocked","step":"report","error":err[-400:] or "refused"}
            if "has_work=true" not in output.read_text(): return {"result":"finished"}
            issue=json.loads(out)["candidate_issue"]
            for arguments in (["--write"],["--check"]):
                code,_,err=self.command(self.sync.main,*arguments)
                if code: return {"result":"blocked","step":"manifest","error":err[-400:]}
            code,text,err=self.command(self.changelog.main,"--report",str(self.report))
            warnings=re.findall(r"::warning::(.*)",text)
            code,text,_=self.command(self.agent.main,"--dry-run")
            if code: warnings.append(text[-300:])
            self.publish(issue,f"issue {issue}"); shutil.rmtree(self.checkpoints); self.checkpoints.mkdir()
            return {"result":"issue concluded","issue":issue,"warnings":warnings}
        try: error=json.loads(err.splitlines()[0])["error"]
        except (ValueError,KeyError,IndexError): return {"result":"blocked","step":"translation","error":(out+err)[-400:]}
        if not self.quick: self.git("checkout","-q","-f","main"); self.git("clean","-fdq","content/it/issues")
        self.command(self.sync.main,"--write"); code,out,err=self.command(self.executor.main,"--publish-reviewed")
        # In the real workflow too the next run goes on after a publication that did not succeed.
        if code: return {"result":"stopped","error":error,"published":False}
        partial=json.loads(out)
        if partial["writes_performed"]:
            code,text,err=self.command(self.sync.main,"--check")
            if code: return {"result":"blocked","step":"publication","error":(err+text)[-400:]}
            self.publish(partial["candidate_issue"],"reviewed pages"); published=True
        return {"result":"stopped","error":error,"published":published}


def break_every_issue(simulation:Simulation)->None:
    """Errors that no rule of the agent foresees, always at the same point of the issue. The kind depends on its number."""
    executor,agent=simulation.executor,simulation.agent
    def current(): return agent.select_next_issue(json.loads((simulation.root/"content/it/manifest.json").read_text(encoding="utf-8")))
    def broken(module,name,kind,error):
        original=getattr(module,name)
        def replacement(*args,**options):
            if (current() or 0)%6==kind: raise error
            return original(*args,**options)
        setattr(module,name,replacement)
    broken(executor,"audit",0,ValueError("the source has changed")); broken(executor,"_load_extracted",1,KeyError("text of a page"))
    broken(executor,"build_page_record",2,TypeError("unexpected")); broken(executor,"build_issue_changes",3,FileNotFoundError("index.html"))
    broken(executor,"plan_related_translations",4,IndexError("unexpected"))
    answer=simulation.fake.answer; simulation.fake.answer=lambda prompt: ["useless"] if (current() or 0)%6==5 else answer(prompt)


def unit_tests(root:Path)->str|None:
    """The tests of the project on the present state of the copy: they must not depend on how far the agent is."""
    result=subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","scripts","-p","test_*.py"],cwd=root,capture_output=True,text=True,
                          env={key:value for key,value in os.environ.items() if not key.startswith(("CINEFEX_","GEMINI_"))})
    return None if result.returncode==0 else " | ".join(re.findall(r"^(?:FAIL|ERROR): \S+",result.stderr,re.M)) or result.stderr[-300:]


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--first",type=int,default=11); parser.add_argument("--last",type=int,default=172)
    parser.add_argument("--seed",type=int,default=1); parser.add_argument("--scale",type=float,default=1,help="0 for no faults")
    parser.add_argument("--worst",action="store_true",help="every issue always fails"); parser.add_argument("--quick",action="store_true")
    parser.add_argument("--unit-tests",type=int,nargs="*",default=[],metavar="RUN",help="also run the unit tests after these simulated runs")
    parser.add_argument("--max-runs",type=int,default=MAX_RUNS_PER_ISSUE,help="runs after which an issue counts as blocked")
    parser.add_argument("--verbose",action="store_true"); options=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="cinefex-simulation-") as directory:
        root=Path(directory)/"repository"; copy_repository(root,not options.quick); prepare(root,options.first)
        if not options.quick:
            for command in (["add","-A"],["-c","user.name=s","-c","user.email=s@localhost","commit","-qm","prepared","--allow-empty"]): subprocess.run(["git",*command],cwd=root,check=True)
        simulation=Simulation(root,options.seed,options.scale,options.quick)
        if options.worst: break_every_issue(simulation)
        runs=on_issue=0; counts={}; errors={}; blocked=None; current=None; warnings=[]
        while blocked is None:
            runs+=1; outcome=simulation.run(); counts[outcome["result"]]=counts.get(outcome["result"],0)+1
            if options.verbose: print(runs,current,json.dumps(outcome,ensure_ascii=False),flush=True)
            if outcome["result"]=="stopped": key=re.sub(r"\d+","N",outcome["error"])[:140]; errors[key]=errors.get(key,0)+1
            warnings+=outcome.get("warnings",[])
            if outcome["result"]=="blocked": blocked=outcome; break
            if runs in options.unit_tests:
                failed=unit_tests(root)
                if failed: blocked={"step":"unit tests","error":failed}; break
            if outcome["result"]=="finished": break
            manifest=json.loads((root/"content/it/manifest.json").read_text(encoding="utf-8")); candidate=simulation.agent.select_next_issue(manifest)
            on_issue=on_issue+1 if candidate==current else 0; current=candidate
            if on_issue>options.max_runs: blocked={"step":"progress","error":f"issue {candidate} not concluded after {on_issue} runs; last: {outcome}"}
            # After issue 172 come the pages set aside and then the second review of issues 1 and 2, which is not part of the sequence.
            if candidate in (None,1,2) or options.last<172 and not options.first<=candidate<=options.last: break
        manifest=json.loads((root/"content/it/manifest.json").read_text(encoding="utf-8"))["issues"]
        pending={number:{key:entry[key] for key in ("pending_pages","pending_titles") if key in entry} for number,entry in manifest.items() if int(number)>=options.first and ("pending_pages" in entry or "pending_titles" in entry)}
        print(json.dumps({"seed":options.seed,"scale":options.scale,"first":options.first,"last":options.last,"blocked":blocked,"next_issue":current,"runs":runs,"requests":simulation.fake.requests,"outcomes":counts,
                          "faults":simulation.fake.kinds,"errors":errors,"pending":pending,"warnings":warnings[:10]},ensure_ascii=False,indent=1))
    return 1 if blocked else 0


if __name__=="__main__": raise SystemExit(main())
