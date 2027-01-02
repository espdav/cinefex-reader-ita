"""Everything that has stopped, or could stop, the translation agent for good."""
import importlib.util,json,os,shutil,tempfile,unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from indexed_translation_source import AUTHORIZED_ARTICLES,extract_indexed_article
from page_refs import issue_page_ref
from translation_agent import load_assignment,select_next_issue,validate_roadmap_phase
from translation_changelog import transition_completed_translation_rd
from translation_cooldown import calculate_cooldown
from translation_executor import _load_extracted,_review_page_batch,_story_sources
from translation_language import is_untranslated
from translation_titles import WORKS,glossary,left_in_english,official,title_problem
from translation_metadata import split_story_titles,story_title_sources
from translation_self_review import DIMENSIONS
import test_translation_executor as base

ROOT=Path(__file__).resolve().parents[1]

def blocks(prompt):
 """The numbered texts at the end of a review or correction request."""
 return json.loads(prompt.rsplit("CANDIDAT",1)[1].split(":\n",1)[1])
def review(corrections=(),score=5):
 return json.dumps({"scores":{key:score for key in DIMENSIONS},"critical_errors":[],"issues":[],"corrections":list(corrections)})

class SourceTests(unittest.TestCase):
 def test_every_issue_can_be_read_before_its_turn_comes(self):
  for issue in range(1,173):
   with self.subTest(issue=issue):
    articles=_load_extracted(ROOT,issue); refs=[page["page"] for item in articles for page in item["pages"]]
    self.assertTrue(refs); self.assertEqual(len(refs),len(set(refs))); self.assertTrue(_story_sources(ROOT,issue)[0])

 def test_the_parts_of_a_page_have_their_own_names_and_lose_nothing(self):
  pages={page["page"]:page for item in _load_extracted(ROOT,5) for page in item["pages"]}
  self.assertTrue(pages["20"]["source_heading"]); self.assertTrue(pages["20.2"]["paragraphs"][0].startswith("With sixteen feature films"))
  shared={page["page"] for item in _load_extracted(ROOT,61) for page in item["pages"]}
  self.assertLessEqual({"11","11.11"},shared)
  self.assertIn("164",{page["page"] for item in _load_extracted(ROOT,78) for page in item["pages"]})
  articles=[{"refs":["5","p7"],"pageAliases":{"p7":"7"}},{"refs":["5"]},{"refs":["7","15.2"]}]
  self.assertEqual([issue_page_ref(articles,*pair) for pair in ((0,"5"),(0,"7.2"),(1,"5"),(1,"5.2"),(2,"7"),(2,"15.2"))],["5","7.2","5.11","5.12","7.11","15.2"])

 def test_every_page_can_enter_the_italian_search_without_stopping_the_site(self):
  spec=importlib.util.spec_from_file_location("search_it",ROOT/"scripts/indexing/build-search-it.py"); search=importlib.util.module_from_spec(spec); spec.loader.exec_module(search)
  for issue in range(1,173):
   rows={str(row[0]) for row in search.read_registered_js(ROOT/f"assets/data/search/text/{issue}.js",f"text/{issue}")["pages"]}
   self.assertFalse([page["page"] for item in _load_extracted(ROOT,issue) for page in item["pages"] if search.source_page(page["page"],rows) not in rows],issue)

 def test_text_outside_the_blocks_is_translated_and_layout_marks_are_not(self):
  first=_load_extracted(ROOT,10)[0]["pages"][0]["paragraphs"]
  self.assertTrue(any(value.startswith("Picture, if you will, a large building") for value in first))
  values=[value for item in _load_extracted(ROOT,72)+_load_extracted(ROOT,73) for page in item["pages"] for value in page["paragraphs"]]
  self.assertFalse([value for value in values if not any(character.isalnum() for character in value)])

 def test_home_and_sidebar_can_write_a_title_differently(self):
  sidebar,home=["A","B long","C"],["A","B","C"]
  self.assertEqual(story_title_sources(sidebar,home),["A","B long","C","B"])
  self.assertEqual(split_story_titles(sidebar,home,["a","b lungo","c","b"]),(["a","b lungo","c"],["a","b","c"]))

class IndexedArticleTests(unittest.TestCase):
 def test_no_source_has_damaged_characters(self):
  for issue in (50,55,70,113,126):
   for item in _load_extracted(ROOT,issue):
    for page in item["pages"]: self.assertNotIn("\ufffd"," ".join([page["source_heading"],*page["paragraphs"],*page["captions"],*page.get("footers",[])]),f"{issue} {page['page']}")

 def test_only_the_authorized_articles_use_the_indexed_text_outside_11_40(self):
  found={}
  for issue in (*range(1,11),*range(41,173)):
   for article in load_assignment(ROOT/f"issues/{issue}/reading.js","CINEFEX_READING")["articles"]:
    if article["format"]=="indexed": found.setdefault(issue,set()).add(article["id"])
  self.assertEqual(found,AUTHORIZED_ARTICLES)
  for issue,ids in AUTHORIZED_ARTICLES.items():
   for item in _load_extracted(ROOT,issue): self.assertEqual("search/text" in item["source_file"],item["article"]["id"] in ids)
  with self.assertRaisesRegex(ValueError,"not authorized"): extract_indexed_article(ROOT,54,{"id":"1"})

class LanguageTests(unittest.TestCase):
 def test_english_is_recognised_and_italian_with_english_names_is_not(self):
  english="Dick Smith sits leisurely in his den of iniquity, the basement workshop of his modest home, and he has the distinction of being a veteran."
  self.assertTrue(is_untranslated(english,english))
  self.assertTrue(is_untranslated("x","Il primo periodo è tradotto. While that honor might seem unremarkable, it is a monument to his tenacity in the face of trouble."))
  self.assertTrue(is_untranslated("article by\nPaul Mandell","article by\nPaul Mandell"))
  for text in ("The Stuff That Dreams Are Made Of, Adam Eisenberg (4-33)","Sinbad and the Eye of the Tiger (1977) 5:1","Dick Smith\nBran Ferren\nJordan Cronenweth",
               "Il matte painting di «The Empire Strikes Back» è stato completato in compositing con il motion control."):
   self.assertFalse(is_untranslated("x" if text.startswith("Il ") else text,text),text)

 def test_the_cooldown_has_a_limit(self):
  now=datetime(2026,12,26,12,tzinfo=timezone.utc)
  until=datetime.fromisoformat(calculate_cooldown(b"",{"Retry-After":"99999999"},now)["blocked_until_utc"].replace("Z","+00:00"))
  self.assertEqual(until-now,timedelta(hours=26))

class TitleTests(unittest.TestCase):
 def test_titles_must_be_italian_and_works_have_their_official_title(self):
  for source,value,story in (("Outland","Outland",True),("OUTLAND","Terra lontana",False),("Jedi Journal","Jedi Journal",False),("Con Air Skyjinks","Con Air Skyjinks",True),
    ("The Altered States of Altered States","Gli stati alterati di Altered States",False),("Low-Tech Effects — The Right Stuff","Effetti a bassa tecnologia - The Right Stuff",False),
    ("Daylight Burned Out And Blown Out","Bruciato e spento",True),("The Spirit of '77","Lo spirito of 77",False)):
   self.assertIsNotNone(title_problem(source,value,story),value)
  for source,value,story in (("Outland","ATMOSFERA ZERO",True),("Alien","Alien",True),("Greg Jein","Greg Jein",True),("Q&A\nPhil Tippett","Q&A\nPhil Tippett",False),("Jedi Journal","Diario Jedi",False),
    ("Quick Cuts: Once More into the Abyss","Tagli rapidi: ancora una volta nell'abisso",True),("The Avengers Initiative","Il progetto Avengers",False),("Toys will be Toys","I giocattoli restano giocattoli",False),
    ("Quick Cuts: Making The Crow Fly","Tagli rapidi: far volare Il corvo",True),("Star Trek","Star Trek: Il film",True)):
   self.assertIsNone(title_problem(source,value,story),value)
  self.assertFalse([title for title in WORKS if title_problem(title,official(title),True) or "–" in official(title)])

 def test_a_title_made_only_of_vfx_terms_stays_in_english(self):
  for source in ("Computer imaging","COMPUTER IMAGING","Motion capture","Matte Painting & Compositing"):
   self.assertEqual(official(source),source); self.assertIsNone(title_problem(source,source,True))
  self.assertIsNotNone(title_problem("Computer imaging","Immagini al computer",True))
  for source in ("Computer imaging today","Rendering the City","Virtual Reality","German special effects","–"):
   self.assertIsNone(official(source)); self.assertIsNotNone(title_problem(source,source,True) if source!="–" else "")
  self.assertIsNone(title_problem("Computer Imaging – An Apple for the Dreamsmiths","Computer imaging - Un apprendistato per i creatori di sogni"))

 def test_the_text_uses_official_titles_but_not_for_ordinary_words(self):
  self.assertEqual(glossary([],"The thing is, the day after we left. The Thing was remade. We saw The Right Stuff."),[{"original":"The Right Stuff","italian":"Uomini veri"}])
  works=glossary(["Outland"]); self.assertTrue(left_in_english("On Outland.","Per Outland.",works)); self.assertFalse(left_in_english("On Outland.","Per Atmosfera zero.",works))

 def test_every_title_of_the_magazine_can_be_accepted_and_every_page_label_follows_the_sidebar(self):
  self.assertIn("page.title=titles.get(page.title)",(ROOT/"assets/js/issue-localization.js").read_text())
  for issue in (3,4): # Already published.
   for story in load_assignment(ROOT/f"issues/{issue}/data.js","ISSUE")["stories"]: self.assertIsNone(title_problem(story["title"],story["title_it"],True))
   for article in load_assignment(ROOT/f"issues/{issue}/reading.js","CINEFEX_READING")["articles"]: self.assertIsNone(title_problem(article["title"],article["title_it"]))

class PartReviewTests(unittest.TestCase):
 def test_a_page_too_long_for_one_answer_is_reviewed_in_parts_and_resumes(self):
  source={"page":"9","source_heading":"H","paragraphs":[f"S{i}" for i in range(6)],"captions":["C"],"footers":["F"]}
  record={"issue":3,"page":"9","heading":"T","translation":"\n\n".join(f"p{i} "+"x"*4000 for i in range(6)),"captions":["d"],"footers":["f"]}
  states=[]; calls=[]
  def reviewer(prompt):
   candidate=prompt.rsplit("CANDIDATO:\n",1)[1]; calls.append(candidate); self.assertLess(len(candidate),10000)
   if len(calls)==4: raise RuntimeError("quota")
   return review({"id":item["id"],"text":item["text"].replace("p0 ","P0 ")} for item in blocks(prompt) if "p0 " in item["text"])
  with self.assertRaisesRegex(RuntimeError,"quota"): _review_page_batch({},[(source,record)],reviewer,resume=None,save=states.append)
  before=len(calls); result=_review_page_batch({},[(source,record)],reviewer,resume=json.loads(json.dumps(states[-1])),save=states.append)[0]
  self.assertEqual(result,{**record,"translation":record["translation"].replace("p0 ","P0 ")})
  self.assertFalse(any("P0 " in value and "p5 " in value for value in calls)); self.assertEqual(sum("p0 " in value for value in calls[before:]),0)

 def test_the_output_limit_divides_a_single_page(self):
  source={"page":"9","source_heading":"","paragraphs":["A","B"],"captions":[],"footers":[]}; record={"page":"9","translation":"a\n\nb","captions":[]}
  def reviewer(prompt):
   if "FONTE E CONTESTO" in prompt and '"part"' not in prompt: raise RuntimeError("Gemini answer reached max_completion_tokens")
   return review()
  self.assertEqual(_review_page_batch({},[(source,record)],reviewer),[record])

class DifficultPageTests(base.ExecutorTests):
 """Only the new cases: the inherited ones already run in their own module."""
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def difficult(self,audit,extract):
  page=self.articles[0]["pages"][0]; self.articles[0]["pages"]=[{**page,"page":str(n),"source_heading":"","paragraphs":[f"Paragraph {n}."]} for n in (4,5,6)]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; order=[]; broken=[True]
  def reviewer(prompt):
   if '"page": "4"' in prompt and broken[0]: return "not json"
   return self.fake_reviewer(prompt)
  def translator(prompt):
   if "MATERIALE SORGENTE JSON:" in prompt: order.append(json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])["pages"][0]["page"])
   return self.fake_translator(prompt)
  checkpoint=self.root/"cp"
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(checkpoint)}):
   with self.assertRaises(RuntimeError) as stopped: execute_issue(self.root,translator,apply=True,reviewer=reviewer)
   self.assertEqual((stopped.exception.failed_page,stopped.exception.failures),("4",1)); self.assertEqual(set(order),{"4","5","6"},"the others go on in the same run")
   self.assertEqual({p.stem for p in (checkpoint/"issue-3/pages").glob("???.json") if json.loads(p.read_text())["stage"]=="reviewed"},{"005","006"})
   broken[0]=False; result=execute_issue(self.root,translator,apply=True,reviewer=reviewer)
   self.assertTrue(result["writes_performed"]); self.assertEqual(result["new_page_ids"],["4","5","6"]); self.assertEqual(json.loads((checkpoint/"issue-3/failures.json").read_text()),{})

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def pending(self,audit,extract,many=False):
  page=self.articles[0]["pages"][0]; self.articles[0]["pages"]=[{**page,"page":str(n),"source_heading":"","paragraphs":[f"Paragraph {n}."]} for n in range(4,10)]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; broken={"4","5","6","7"} if many else {"4"}; asked=[]
  def reviewer(prompt):
   asked.append(prompt)
   if any(f'"page": "{n}"' in prompt for n in broken): return "not json"
   return self.fake_reviewer(prompt)
  run=lambda: execute_issue(self.root,self.fake_translator,apply=True,reviewer=reviewer)
  entry=lambda: json.loads((self.root/"content/it/manifest.json").read_text())["issues"]["3"]
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(self.root/"cp")}):
   for _ in range(20 if many else 5):
    with self.assertRaises(RuntimeError): run()
   if many:
    with self.assertRaises(RuntimeError): run() # Too many: something is broken, the agent does not go on.
    return
   asked.clear(); result=run(); saved=entry()
   self.assertFalse(any('"page": "4"' in prompt for prompt in asked),"the page set aside is not asked again")
   self.assertEqual((result["pending_pages"],result["translation_complete_after_commit"],result["writes_performed"]),({"4":5},False,True))
   self.assertEqual((saved["pending_pages"],saved["translation_complete"],saved["translated_pages"],sorted(saved["reviewed_pages"])),({"4":5},False,["5","6","7","8","9"],["5","6","7","8","9"]))
   # Months later, without the cache: only that page is done, then the issue is complete.
   shutil.rmtree(self.root/"cp"); broken.clear(); asked.clear(); result=run(); saved=entry()
   self.assertFalse(any('"page": "5"' in prompt for prompt in asked)); self.assertEqual(result["new_page_ids"],["4"])
   self.assertTrue(saved["translation_complete"]); self.assertNotIn("pending_pages",saved); self.assertNotIn("reviewed_pages",saved)
 def many(self): self.pending(many=True)

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def in_a_row(self,audit,extract):
  """One bad page costs only itself; three in a row are a fault, and the quota ends the run at once."""
  page=self.articles[0]["pages"][0]; self.articles[0]["pages"]=[{**page,"page":str(n),"source_heading":"","paragraphs":[f"Paragraph {n}."]} for n in range(4,12)]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  def run(broken,error=None):
   seen=[]
   def reviewer(prompt):
    number=next((n for n in range(4,12) if f'"page": "{n}"' in prompt),None)
    if number: seen.append(number)
    if number in broken:
     if error: raise error
     return "not json"
    return self.fake_reviewer(prompt)
   with tempfile.TemporaryDirectory() as directory,patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":directory}):
    with self.assertRaises(RuntimeError): execute_issue(self.root,self.fake_translator,apply=True,reviewer=reviewer)
   return sorted(set(seen))
  self.assertEqual(run({4,6,7,9}),[4,5,6,7,8,9,10,11]); self.assertEqual(run({5,6,7}),[4,5,6,7]); self.assertEqual(run({5},RuntimeError("quota")),[4,5])

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def english(self,audit,extract):
  text="The model was built by the crew with great care and it was ready for the camera within a week."
  self.articles[0]["pages"][0]["paragraphs"]=[text]; audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; asked=[]
  def translator(prompt):
   if "MATERIALE SORGENTE JSON:" not in prompt: return self.fake_translator(prompt)
   asked.append(prompt); answer=json.loads(self.fake_translator(prompt))
   if json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])["pages"][0]["paragraphs"]: answer["pages"][0]["paragraphs"]=[text if len(asked)==1 else "Il modello era pronto per la macchina da presa in una settimana."]
   return json.dumps(answer)
  execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)
  record=json.loads((self.root/"content/it/issues/3/pages/004.json").read_text()); self.assertTrue(record["translation"].startswith("Il modello era pronto"))
  self.assertIn("rimasto in inglese",asked[1])
  # A published page that is still in English is translated again.
  record["translation"]=text; (self.root/"content/it/issues/3/pages/004.json").write_text(json.dumps(record)); asked.clear()
  execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)
  self.assertTrue(json.loads((self.root/"content/it/issues/3/pages/004.json").read_text())["translation"].startswith("Il modello era pronto"))

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def titles(self,audit,extract,stubborn=False):
  """Issue 4 was completed with English titles: a model that leaves them in English, and a reviewer that brings them back."""
  heading="THE ALTERED STATES OF\nALTERED STATES"; story,article=["Altered States","Miniature Giant"],"The Altered States of Altered States"
  (self.root/"issues/3/data.js").write_text("window.ISSUE="+json.dumps({"issue":3,"stories":[{"title":title} for title in story]})+";")
  (self.root/"assets/data/catalog.js").write_text("window.CATALOG="+json.dumps([{"issue":3,"stories":story}])+";")
  (self.root/"issues/3/reading.js").write_text("window.CINEFEX_READING="+json.dumps({"articles":[{"id":"a","title":article,"author":"W"}]})+";")
  self.articles[0]["pages"][0]["source_heading"]=heading; audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; refused=[]
  italian={"Miniature Giant":"Il gigante delle miniature",article:"Gli stati alterati di Stati di allucinazione"}
  def translator(prompt):
   again="rifiutat" in prompt; refused.append(again)
   for key in ("source_article_titles","source_titles"):
    if f'"{key}"' in prompt:
     values=json.loads(prompt[prompt.rindex('{"issue"'):])[key]; return json.dumps({"titles":[italian.get(v,v) if again and not stubborn else v for v in values]})
   answer=json.loads(self.fake_translator(prompt))
   for page in answer.get("pages",[]):
    if page["heading"]: page["heading"]=italian[article] if again and not stubborn else heading
   return json.dumps(answer)
  def reviewer(prompt):
   english={"story_titles":list(story),"article_titles":[article],"heading":[heading]}
   return review({"id":item["id"],"text":english[item["field"]].pop(0)} for item in blocks(prompt) if item["field"] in english)
  entry=lambda: json.loads((self.root/"content/it/manifest.json").read_text())["issues"]["3"]
  if stubborn:
   with self.assertRaisesRegex(ValueError,"not in Italian") as stopped: execute_issue(self.root,translator,apply=True,reviewer=reviewer)
   self.assertFalse(entry()["translation_complete"]); self.assertNotIn("Altered",str(stopped.exception))
   # The pages are all there but a title never passes: after five runs the titles are set aside, never published in English.
   self.articles[0]["pages"][0]["source_heading"]=""
   with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(self.root/"cp")}):
    for _ in range(4):
     with self.assertRaises(ValueError): execute_issue(self.root,translator,apply=True,reviewer=reviewer)
    result=execute_issue(self.root,translator,apply=True,reviewer=reviewer); saved=entry()
    self.assertEqual((result["pending_titles"],result["translation_complete_after_commit"],saved["pending_titles"],saved["translation_complete"],saved["translated_pages"],sorted(saved["reviewed_pages"])),(5,False,5,False,["4"],["4"]))
    self.assertNotIn("title_it",(self.root/"issues/3/data.js").read_text()); self.assertNotIn("stories_it",(self.root/"assets/data/catalog.js").read_text())
    shutil.rmtree(self.root/"cp"); stubborn=False; result=execute_issue(self.root,translator,apply=True,reviewer=reviewer); saved=entry()
   self.assertTrue(saved["translation_complete"]); self.assertNotIn("pending_titles",saved); self.assertNotIn("reviewed_pages",saved); return
  execute_issue(self.root,translator,apply=True,reviewer=reviewer); self.assertTrue(entry()["translation_complete"]); self.assertIn(True,refused)
  issue=load_assignment(self.root/"issues/3/data.js","ISSUE"); catalog=load_assignment(self.root/"assets/data/catalog.js","CATALOG")
  self.assertEqual([s["title_it"] for s in issue["stories"]],["Stati di allucinazione","Il gigante delle miniature"]); self.assertEqual(catalog[0]["stories_it"],["Stati di allucinazione","Il gigante delle miniature"])
  self.assertEqual(load_assignment(self.root/"issues/3/reading.js","CINEFEX_READING")["articles"][0]["title_it"],italian[article])
  path=self.root/"content/it/issues/3/pages/004.json"; record=json.loads(path.read_text()); self.assertEqual(record["heading"],italian[article])
  # Titles already published in English are corrected too.
  path.write_text(json.dumps({**record,"heading":heading})); issue["stories"][0]["title_it"]="Altered States"; (self.root/"issues/3/data.js").write_text("window.ISSUE="+json.dumps(issue)+";")
  catalog[0]["stories_it"][0]="Altered States"; (self.root/"assets/data/catalog.js").write_text("window.CATALOG="+json.dumps(catalog)+";")
  execute_issue(self.root,translator,apply=True,reviewer=reviewer)
  self.assertEqual(json.loads(path.read_text())["heading"],italian[article]); self.assertEqual(load_assignment(self.root/"issues/3/data.js","ISSUE")["stories"][0]["title_it"],"Stati di allucinazione")
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def works(self,audit,extract):
  self.articles[0]["pages"][0].update(source_heading="",paragraphs=["We saw The Right Stuff."]); audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; asked=[]
  def translator(prompt):
   if prompt.startswith("CORREZIONE EDITORIALE"):
    asked.append(prompt); return json.dumps({"corrections":[{"id":item["id"],"text":item["text"].replace("The Right Stuff","Uomini veri")} for item in blocks(prompt) if "The Right Stuff" in item["text"]]})
   answer=json.loads(self.fake_translator(prompt))
   if "pages" in answer and answer["pages"][0]["paragraphs"]: answer["pages"][0]["paragraphs"]=["Abbiamo visto The Right Stuff."]
   return json.dumps(answer)
  path=self.root/"content/it/issues/3/pages/004.json"; run=lambda: execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(self.root/"cp")}):
   run(); self.assertEqual(json.loads(path.read_text())["translation"],"Abbiamo visto Uomini veri."); self.assertEqual(len(asked),1)
   # A page certified before this rule existed is corrected too, and only once.
   saved=self.root/"cp/issue-3/pages/004.json"; value=json.loads(saved.read_text()); value["titles"]=False; value["record"]["translation"]="Abbiamo visto The Right Stuff."; saved.write_text(json.dumps(value))
   run(); self.assertEqual(json.loads(path.read_text())["translation"],"Abbiamo visto Uomini veri."); run(); self.assertEqual(len(asked),2)
 def stubborn(self): self.titles(stubborn=True)
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def terms(self,audit,extract):
  """A technical term translated by the model is corrected in its block; the page is not translated again in the next runs."""
  self.articles[0]["pages"][0].update(source_heading="",paragraphs=["A frontlit blue screen."]); audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; asked=[]; able=[False]
  def translator(prompt):
   if prompt.startswith("CORREZIONE EDITORIALE"):
    asked.append("correct"); self.assertIn("bluescreen",prompt); return json.dumps({"corrections":[{"id":item["id"],"text":item["text"].replace("schermo blu","bluescreen")} for item in blocks(prompt)] if able[0] else []})
   answer=json.loads(self.fake_translator(prompt))
   if "pages" in answer and answer["pages"][0]["paragraphs"]: asked.append("translate"); answer["pages"][0]["paragraphs"]=["Uno schermo blu illuminato."]
   return json.dumps(answer)
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(self.root/"cp")}):
   with self.assertRaisesRegex(ValueError,"technical terms not kept in English: paragraph 1: bluescreen"): execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)
   self.assertEqual(asked,["translate"]*2+["correct"]*3); asked.clear(); able[0]=True
   execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer); self.assertEqual(asked,["correct"])
  self.assertEqual(json.loads((self.root/"content/it/issues/3/pages/004.json").read_text())["translation"],"Uno bluescreen illuminato.")
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def unreadable(self,audit,extract):
  """An article whose preliminary reading never works is translated without it, and no page is blamed."""
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  translator=lambda prompt: "{}" if '"context_article"' in prompt else self.fake_translator(prompt)
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(self.root/"cp")}):
   for _ in range(2):
    with self.assertRaisesRegex(ValueError,"Article context"): execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)
   self.assertEqual(json.loads((self.root/"cp/issue-3/failures.json").read_text()),{"article-0":2})
   self.assertTrue(execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)["translation_complete_after_commit"])

from translation_executor import execute_issue,_translate_page_units
class ExecutorBlockTests(unittest.TestCase):
 def run_case(self,name):
  case=DifficultPageTests(name); case.setUp()
  try: getattr(case,name)()
  finally: case.tearDown()
 def test_a_page_that_always_fails_waits_and_the_others_go_on(self): self.run_case("difficult")
 def test_english_is_never_accepted_and_is_corrected_when_already_published(self): self.run_case("english")

 def test_titles_in_english_are_corrected_everywhere(self): self.run_case("titles")
 def test_works_named_in_english_in_the_text_are_corrected(self): self.run_case("works")
 def test_an_issue_with_titles_in_english_is_never_complete(self): self.run_case("stubborn")
 def test_a_translated_technical_term_is_corrected_in_its_block(self): self.run_case("terms")
 def test_an_article_that_cannot_be_read_first_is_translated_anyway(self): self.run_case("unreadable")
 def test_one_answer_too_long_does_not_block_a_short_text_for_ever(self):
  page={"page":"4","source_heading":"","paragraphs":["Short."],"captions":[],"footers":[]}; saved=[]
  def stop(prompt): raise RuntimeError("Gemini answer reached max_completion_tokens")
  with self.assertRaisesRegex(ValueError,"indivisible"): _translate_page_units(3,{},page,stop,progress=saved.append)
  self.assertEqual(saved,[]) # Nothing remembers that it was divided: the next run asks again.
 def test_after_five_runs_a_page_is_set_aside_and_later_completed(self): self.run_case("pending")
 def test_with_many_failing_pages_the_agent_insists(self): self.run_case("many")
 def test_an_issue_that_does_not_advance_leaves_its_place_whatever_the_reason(self):
  from repository_copy import linked_repository
  from translation_agent import select_next_issue
  from translation_executor import count_run_without_progress,set_aside_issue
  with tempfile.TemporaryDirectory() as directory:
   root=linked_repository(Path(directory)/"real",{n:{"translation_complete":True} for n in range(3,11)}); saved=Path(directory)/"cp"
   manifest=lambda: json.loads((root/"content/it/manifest.json").read_text())
   self.assertEqual([count_run_without_progress(root,saved) for _ in range(5)],[1,2,3,4,5])
   page=saved/"issue-11/pages/005.json"; page.parent.mkdir(parents=True); page.write_text(json.dumps({"stage":"reviewed","page":"5"}))
   self.assertEqual([count_run_without_progress(root,saved) for _ in range(2)],[1,2],"one more page starts the count again")
   for name in ("audit","_load_extracted"):
    with self.subTest(name),patch("translation_executor."+name,side_effect=KeyError("unexpected")): # Not even what is missing can be known.
     issue=select_next_issue(manifest()); result=set_aside_issue(root,saved); self.assertEqual(result["candidate_issue"],issue)
     entry=manifest()["issues"][str(issue)]; self.assertEqual((entry["pending_titles"],entry["translation_complete"]),(5,False)); self.assertEqual(select_next_issue(manifest()),issue+1)
 def test_a_bad_page_does_not_end_the_run_but_three_in_a_row_do(self): self.run_case("in_a_row")

 def test_the_sequence_goes_on_and_comes_back_to_the_pages_set_aside(self):
  done=lambda: {"status":"in_progress","verified":False,"translation_complete":True}
  issues={str(n):done() for n in range(1,173)}
  for n in (1,2): issues[str(n)]["editorial_review_complete"]=False
  def choose(): return select_next_issue({"issues":issues})
  issues["5"].update(translation_complete=False,pending_pages={"20":5})
  for n in range(6,173): issues[str(n)]["translation_complete"]=False
  self.assertEqual(choose(),6)
  for n in range(6,173): issues[str(n)]["translation_complete"]=True
  self.assertEqual(choose(),5)
  issues["9"].update(translation_complete=False,pending_pages={"7":5}); issues["5"]["pending_pages"]={"20":10}; self.assertEqual(choose(),9)
  issues["9"]["pending_pages"]={"7":10}; self.assertEqual(choose(),1)
  for n in (1,2): issues[str(n)]["editorial_review_complete"]=True
  self.assertEqual(choose(),5)
  roadmap=(ROOT/"ROADMAP.md").read_text()
  if "RD-05" in transition_completed_translation_rd(roadmap,{"issues":{str(n):done() for n in range(1,173)}})[1]:
   self.assertIn("RD-05",transition_completed_translation_rd(roadmap,{"issues":issues})[1])
  self.assertEqual(validate_roadmap_phase(roadmap,5,True),"PENDING-PAGES")

def load_tests(loader,standard,pattern):
 suite=unittest.TestSuite()
 for case in (SourceTests,IndexedArticleTests,LanguageTests,TitleTests,PartReviewTests,ExecutorBlockTests): suite.addTests(loader.loadTestsFromTestCase(case))
 return suite

if __name__=="__main__": unittest.main()
