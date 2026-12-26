import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from translation_executor import execute_issue

class ExecutorTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
  (self.root/"issues/3").mkdir(parents=True); (self.root/"assets/data").mkdir(parents=True)
  (self.root/"content/it").mkdir(parents=True)
  (self.root/"issues/3/index.html").write_text('<script src="data.js"></script><script src="../../assets/js/reader.js"></script>',encoding="utf-8")
  (self.root/"issues/3/reading.js").write_text('window.CINEFEX_READING={"articles":[{"id":"a","title":"Article","author":"Writer"}]};',encoding="utf-8")
  (self.root/"issues/3/data.js").write_text('window.ISSUE={"issue":3,"stories":[{"title":"Story"}]};',encoding="utf-8")
  (self.root/"assets/data/catalog.js").write_text('window.CATALOG=[{"issue":3,"stories":["Story"]}];',encoding="utf-8")
  (self.root/"content/it/manifest.json").write_text(json.dumps({"completed_issues":0,"issues":{"3":{"status":"not_started","translated_pages":[],"verified":False,"translation_complete":False}}}),encoding="utf-8")
  self.articles=[{"article_id":"a","source_file":"issues/3/assets/source.html","pages":[
   {"page":"4","source_heading":"TITLE","paragraphs":["First paragraph.","Second paragraph."],"captions":["A caption"],"footers":["Footer source"]}]}]
 def tearDown(self): self.tmp.cleanup()
 def fake_reviewer(self,prompt):
  from translation_self_review import DIMENSIONS
  marker="OUTPUT CANDIDATO:\n" if "OUTPUT CANDIDATO:\n" in prompt else "TESTO ITALIANO CANDIDATO:\n"
  candidate=prompt.rsplit(marker,1)[1]
  return json.dumps({"scores":{key:5 for key in DIMENSIONS},"critical_errors":[],"issues":[],"corrected_output":candidate})
 def fake_translator(self,prompt):
  if '"context_article"' in prompt: return json.dumps({"summary":"Sintesi","style":"tecnico","people":[],"works":[],"terms":[{"original":"model","italian":"modellino"}]})
  if '"related_source_titles"' in prompt: return json.dumps({"titles":["Star Wars"]})
  if '"source_article_titles"' in prompt: return json.dumps({"titles":["Titolo articolo IT"]})
  if '"source_titles"' in prompt: return json.dumps({"titles":["Titolo italiano"]})
  source=json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])
  return json.dumps({"pages":[{"page":p["page"],"heading":"Titolo" if p["source_heading"] else "",
    "paragraphs":["IT "+v if v else "" for v in p["paragraphs"]],
    "captions":["IT "+v if v else "" for v in p["captions"]],"footers":["IT "+v if v else "" for v in p.get("footers",[])]} for p in source["pages"]]},ensure_ascii=False)
 @patch("translation_executor._load_extracted")
 @patch("translation_executor.audit")
 def test_orphan_page_without_authorized_source_blocks_before_model(self,audit,extracted):
  audit.return_value={"candidate_issue":2}
  extracted.return_value=[{"article":{"id":"a","title":"Article","author":""},"source_file":"native.html","pages":[{"page":"4","source_heading":"","paragraphs":["Source"],"captions":[],"footers":[]}]}]
  orphan_dir=self.root/"content/it/issues/2/pages"; orphan_dir.mkdir(parents=True)
  (orphan_dir/"003.json").write_text(json.dumps({"issue":2,"page":"3","translation":"Existing OCR-derived text"}),encoding="utf-8")
  calls=[]
  def translator(prompt): calls.append(prompt); return self.fake_translator(prompt)
  with self.assertRaisesRegex(ValueError,"lack authorized source coverage"):
   execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)
  self.assertEqual(calls,[])

 @patch("translation_executor.audit")
 def test_live_apply_requires_explicit_editorial_reviewer(self,audit):
  audit.return_value={"candidate_issue":3}
  before={p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
  with self.assertRaisesRegex(ValueError,"without iterative editorial self-review"):
   execute_issue(self.root,self.fake_translator,apply=True)
  after={p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
  self.assertEqual(before,after)

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_mock_translation_stages_complete_issue_without_writing(self,audit,extract):
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  result=execute_issue(self.root,self.fake_translator,apply=False)
  self.assertEqual(result["new_page_count"],1); self.assertGreater(result["translator_calls"],3)
  self.assertFalse(result["writes_performed"])
  self.assertFalse((self.root/"content/it/issues/3/pages/004.json").exists())
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_atomic_apply_updates_pages_metadata_and_manifest(self,audit,extract):
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  result=execute_issue(self.root,self.fake_translator,apply=True,reviewer=self.fake_reviewer)
  self.assertTrue(result["writes_performed"])
  page=json.loads((self.root/"content/it/issues/3/pages/004.json").read_text())
  manifest=json.loads((self.root/"content/it/manifest.json").read_text())
  issue=(self.root/"issues/3/data.js").read_text(); catalog=(self.root/"assets/data/catalog.js").read_text()
  self.assertEqual(page["translation"],"IT First paragraph.\n\nIT Second paragraph.")
  self.assertTrue(manifest["issues"]["3"]["translation_complete"])
  self.assertFalse(manifest["issues"]["3"]["verified"])
  reading=(self.root/"issues/3/reading.js").read_text()
  self.assertIn("Titolo italiano",issue); self.assertIn("Titolo italiano",catalog)
  self.assertIn("Titolo articolo IT",reading)
  index=(self.root/"issues/3/index.html").read_text(encoding="utf-8")
  self.assertLess(index.index("issue-localization.js"),index.index("reader.js"))
  self.assertLess(index.index("reader.js"),index.index("assets/js/i18n.js"))
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_translator_failure_leaves_repository_files_untouched(self,audit,extract):
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  before={p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
  def fail(prompt): raise RuntimeError("model unavailable")
  with self.assertRaises(RuntimeError): execute_issue(self.root,fail,apply=True,reviewer=self.fake_reviewer)
  after={p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
  self.assertEqual(before,after)
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_metadata_checkpoint_survives_later_metadata_quota_failure(self,audit,extract):
  import os
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  checkpoint=self.root/"metadata-checkpoints"
  env={"CINEFEX_CHECKPOINT_DIR":str(checkpoint)}
  with patch.dict(os.environ,env,clear=False):
   def fail_after_story_title(prompt):
    if '"source_article_titles"' in prompt:
     raise RuntimeError("simulated quota exhaustion during article titles")
    return self.fake_translator(prompt)
   with self.assertRaisesRegex(RuntimeError,"article titles"):
    execute_issue(self.root,fail_after_story_title,apply=True,reviewer=self.fake_reviewer)
   saved=checkpoint/"issue-3/metadata/story-titles.json"
   self.assertTrue(saved.is_file())
   self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["stage"],"translated")
   second_prompts=[]
   def resume_metadata(prompt):
    second_prompts.append(prompt)
    if "MATERIALE SORGENTE JSON:" in prompt or '"source_titles"' in prompt:
     raise AssertionError("A persisted translation was generated again")
    return self.fake_translator(prompt)
   result=execute_issue(self.root,resume_metadata,apply=True,reviewer=self.fake_reviewer)
  self.assertTrue(result["writes_performed"])
  self.assertFalse(any('"source_titles"' in prompt for prompt in second_prompts))

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_translated_checkpoint_survives_reviewer_failure_and_resumes_without_retranslation(self,audit,extract):
  import os
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  checkpoint=self.root/"persistent-checkpoints"
  env={"CINEFEX_CHECKPOINT_DIR":str(checkpoint)}
  prompts=[]
  def translator(prompt):
   prompts.append(prompt)
   return self.fake_translator(prompt)
  def reviewer_fails(prompt): raise RuntimeError("simulated quota exhaustion during review")
  with patch.dict(os.environ,env,clear=False):
   with self.assertRaisesRegex(RuntimeError,"simulated quota exhaustion"):
    execute_issue(self.root,translator,apply=True,reviewer=reviewer_fails)
   saved=checkpoint/"issue-3/pages/004.json"
   self.assertTrue(saved.is_file())
   self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["stage"],"translated")
   prompts.clear()
   def must_not_retranslate(prompt):
    prompts.append(prompt)
    if "MATERIALE SORGENTE JSON:" in prompt:
     raise AssertionError("A persisted page translation was generated again")
    return self.fake_translator(prompt)
   result=execute_issue(self.root,must_not_retranslate,apply=True,reviewer=self.fake_reviewer)
  self.assertTrue(result["writes_performed"])
  self.assertFalse(any("MATERIALE SORGENTE JSON:" in prompt for prompt in prompts))
  self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["stage"],"reviewed")

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_only_reviewed_pages_are_published_before_the_issue_is_complete(self,audit,extract):
  import os
  from translation_executor import publish_reviewed_pages
  page=self.articles[0]["pages"][0]
  self.articles[0]["pages"]=[page,{**page,"page":"5","source_heading":""},{**page,"page":"6","source_heading":""}]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  checkpoint=self.root/"cp"; pages=self.root/"content/it/issues/3/pages"; manifest=lambda: json.loads((self.root/"content/it/manifest.json").read_text())["issues"]["3"]
  self.assertFalse(publish_reviewed_pages(self.root,checkpoint)["writes_performed"]); self.assertFalse(pages.exists())
  def reviewer(prompt):
   if '"page": "5"' in prompt: raise RuntimeError("review failed")
   return self.fake_reviewer(prompt)
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(checkpoint)}):
   with self.assertRaisesRegex(RuntimeError,"review failed"): execute_issue(self.root,self.fake_translator,apply=True,reviewer=reviewer)
   self.assertFalse(pages.exists())
   first=publish_reviewed_pages(self.root,checkpoint)
   self.assertEqual((first["published_pages"],first["available_pages"],first["source_pages"],first["model_invoked"]),(1,1,3,False))
   self.assertEqual([p.name for p in pages.iterdir()],["004.json"],"page 5 is translated but not reviewed")
   self.assertEqual((manifest()["status"],manifest()["translated_pages"],manifest()["translation_complete"],manifest()["verified"]),("in_progress",["4"],False,False))
   html=(self.root/"issues/3/index.html").read_text(); self.assertIn("issue-localization.js",html); self.assertIn("i18n.js",html)
   self.assertFalse(publish_reviewed_pages(self.root,checkpoint)["writes_performed"],"nothing new")
   calls=[]
   result=execute_issue(self.root,self.fake_translator,apply=True,reviewer=lambda p:calls.append(p) or self.fake_reviewer(p))
  self.assertTrue(result["writes_performed"]); self.assertFalse(any('"page": "4"' in p for p in calls),"a published page is not reviewed again")
  self.assertEqual((manifest()["translated_pages"],manifest()["translation_complete"]),(["4","5","6"],True))
  self.assertFalse(publish_reviewed_pages(self.root,checkpoint)["writes_performed"])

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_published_pages_survive_a_lost_cache_and_old_reviews_are_repeated_with_the_context(self,audit,extract):
  import os,shutil
  from translation_executor import publish_reviewed_pages
  page=self.articles[0]["pages"][0]; self.articles[0]["pages"]=[page,{**page,"page":"5","source_heading":""}]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; checkpoint=self.root/"cp"
  def reviewer(prompt):
   if '"page": "5"' in prompt: raise RuntimeError("stop")
   return self.fake_reviewer(prompt)
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(checkpoint)}):
   with self.assertRaisesRegex(RuntimeError,"stop"): execute_issue(self.root,self.fake_translator,apply=True,reviewer=reviewer)
   saved=checkpoint/"issue-3/pages/004.json"; old=json.loads(saved.read_text()); del old["context"]; saved.write_text(json.dumps(old))
   self.assertEqual(publish_reviewed_pages(self.root,checkpoint)["published_pages"],1)
   calls=[]
   with self.assertRaisesRegex(RuntimeError,"stop"): execute_issue(self.root,self.fake_translator,apply=True,reviewer=lambda p:calls.append(p) or reviewer(p))
   self.assertTrue(any('"page": "4"' in p for p in calls)); self.assertTrue(json.loads(saved.read_text())["context"])
   shutil.rmtree(checkpoint)
   sources=[]
   def translator(prompt): sources.append(prompt); return self.fake_translator(prompt)
   self.assertTrue(execute_issue(self.root,translator,apply=True,reviewer=self.fake_reviewer)["writes_performed"])
  self.assertFalse(any('"page":"4"' in p.split("MATERIALE SORGENTE JSON:")[1] for p in sources if "MATERIALE SORGENTE JSON:" in p),"a published page is not translated again")

 def test_parts_of_a_divided_group_are_not_translated_again(self):
  from translation_executor import _translate_page_units
  page={"page":"7","source_heading":"","paragraphs":["One.","Two.","Three.","Four."],"captions":[],"footers":[]}; saved=[]; first=[]
  def source(prompt): return json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])["pages"][0]["paragraphs"]
  def stops(prompt):
   first.append(source(prompt))
   if len(first[-1])==4: raise RuntimeError("max_completion_tokens")
   if first[-1]==["Three.","Four."]: raise RuntimeError("quota")
   return self.fake_translator(prompt)
  article={"id":"a","title":"A","author":""}
  with self.assertRaisesRegex(RuntimeError,"quota"): _translate_page_units(3,article,page,stops,progress=lambda s:saved.append(json.loads(json.dumps(s))))
  second=[]
  result=_translate_page_units(3,article,page,lambda p:second.append(source(p)) or self.fake_translator(p),resume=saved[-1])
  self.assertEqual(second,[["Three.","Four."]]); self.assertEqual(result["paragraphs"],["IT One.","IT Two.","IT Three.","IT Four."])

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_certified_pages_are_remembered_without_the_cache(self,audit,extract):
  import os,shutil
  from translation_executor import publish_reviewed_pages
  page=self.articles[0]["pages"][0]; self.articles[0]["pages"]=[page,{**page,"page":"5","source_heading":""}]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles; checkpoint=self.root/"cp"; calls=[]
  def reviewer(prompt):
   if '"page": "5"' in prompt: raise RuntimeError("stop")
   return self.fake_reviewer(prompt)
  entry=lambda: json.loads((self.root/"content/it/manifest.json").read_text())["issues"]["3"]
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(checkpoint)}):
   with self.assertRaisesRegex(RuntimeError,"stop"): execute_issue(self.root,self.fake_translator,apply=True,reviewer=reviewer)
   publish_reviewed_pages(self.root,checkpoint); self.assertEqual(list(entry()["reviewed_pages"]),["4"])
   shutil.rmtree(checkpoint)
   execute_issue(self.root,self.fake_translator,apply=True,reviewer=lambda p:calls.append(p) or self.fake_reviewer(p))
  self.assertFalse(any('"page": "4"' in p for p in calls)); self.assertNotIn("reviewed_pages",entry()); self.assertTrue(entry()["translation_complete"])

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_interrupted_at_every_single_request_the_work_always_moves_forward(self,audit,extract):
  import os
  page=self.articles[0]["pages"][0]; self.articles[0]["pages"]=[page,{**page,"page":"5","source_heading":""}]
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  answered=[]; left=[0]
  def once(call):
   def run(prompt):
    if left[0]==0: raise RuntimeError("quota")
    left[0]-=1; answered.append(prompt); return call(prompt)
   return run
  with patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":str(self.root/"cp")}):
   for attempt in range(40):
    left[0]=1
    try: result=execute_issue(self.root,once(self.fake_translator),apply=True,reviewer=once(self.fake_reviewer)); break
    except RuntimeError: pass
  self.assertTrue(result["writes_performed"]); self.assertEqual(len(answered),len(set(answered)),"no request is ever sent twice")
  self.assertEqual(len(answered),attempt+1)

 def test_partial_page_checkpoint_resumes_after_completed_editorial_group(self):
  from translation_executor import _translate_page_units
  article={"id":"a","title":"Article","author":"Writer"}
  page={"page":"70","source_heading":"","paragraphs":["A"*2000,"B"*2000],"captions":[],"footers":[]}
  saved=[]; calls=[]
  def fail_second(prompt):
   calls.append(prompt)
   if len(calls)==2: raise RuntimeError("quota exhausted")
   return self.fake_translator(prompt)
  with self.assertRaisesRegex(RuntimeError,"quota exhausted"):
   _translate_page_units(3,article,page,fail_second,progress=lambda state:saved.append(state))
  self.assertEqual(len(saved),1)
  self.assertEqual(saved[0]["done"]["paragraphs"],[0])
  resumed_calls=[]
  def translate_remaining(prompt):
   resumed_calls.append(prompt)
   return self.fake_translator(prompt)
  result=_translate_page_units(3,article,page,translate_remaining,resume=saved[-1])
  self.assertEqual(result["paragraphs"],["IT "+"A"*2000,"IT "+"B"*2000])
  self.assertEqual(len(resumed_calls),1)
  self.assertIn("B"*100,prompt_text:=resumed_calls[0])
  self.assertNotIn("A"*100,prompt_text.split("MATERIALE SORGENTE JSON:")[1],"already translated: present only as Italian context")

 def test_dense_page_is_translated_in_bounded_paragraph_groups(self):
  from translation_executor import _translate_page_units
  page={"page":"60","source_heading":"A heading","paragraphs":["A"*1500,"B"*1500,"C"*1500,"D"*1500],
        "captions":["Caption one","Caption two"],"footers":["Footer"]}
  prompts=[]
  def translator(prompt):
   prompts.append(prompt)
   return self.fake_translator(prompt)
  result=_translate_page_units(3,{"id":"a","title":"Article","author":"Writer"},page,translator)
  self.assertEqual(len(prompts),4)
  self.assertEqual(result["paragraphs"],["IT "+"A"*1500,"IT "+"B"*1500,"IT "+"C"*1500,"IT "+"D"*1500])
  self.assertTrue(all(len(json.loads(p.split("MATERIALE SORGENTE JSON:\n",1)[1])["pages"][0]["paragraphs"])<=2 for p in prompts))
  self.assertTrue(all(len(p)<14000 for p in prompts))

 def test_malformed_unit_response_gets_one_strict_format_repair(self):
  from translation_executor import _translate_page_units
  page={"page":"61","source_heading":"","paragraphs":["Source paragraph."],"captions":[],"footers":[]}
  prompts=[]
  def translator(prompt):
   prompts.append(prompt)
   if len(prompts)==1: return json.dumps({"pages":[],"extra":"not allowed"})
   return self.fake_translator(prompt)
  result=_translate_page_units(3,{"id":"a","title":"Article","author":"Writer"},page,translator)
  self.assertEqual(result["paragraphs"],["IT Source paragraph."])
  self.assertEqual(len(prompts),2)
  self.assertIn("risposta precedente",prompts[1])

 def _units(self,paragraphs,answer):
  from translation_executor import _translate_page_units
  page={"page":"33","source_heading":"TITLE","paragraphs":paragraphs,"captions":[],"footers":[]}
  calls=[]
  def translator(prompt):
   source=json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])["pages"][0]; calls.append(source["paragraphs"])
   return json.dumps({"pages":[{"page":"33","heading":"TITOLO" if source["source_heading"] else "","paragraphs":answer(source["paragraphs"]),"captions":[],"footers":[]}]})
  return _translate_page_units(4,{"id":"1","title":"A","author":"B"},page,translator),calls

 def test_list_of_names_returned_one_per_line_is_put_together_again(self):
  names="Dick Smith\nBran Ferren\nCarl Fullerton"
  result,calls=self._units([names,"Text one.","Text two."],lambda values:[line for value in values for line in value.split("\n")])
  self.assertEqual(result["paragraphs"],[names,"Text one.","Text two."]); self.assertEqual(result["heading"],"TITOLO")
  self.assertEqual([len(c) for c in calls],[3,3,1,1,2])

 def test_empty_lines_inside_a_block_do_not_become_paragraphs(self):
  result,_=self._units(["A\nB","C"],lambda values:[v.replace("\n","\n\n") for v in values]); self.assertEqual(result["paragraphs"],["A\nB","C"])

 def test_wrong_count_on_one_indivisible_block_still_stops(self):
  with self.assertRaisesRegex(ValueError,"paragraph count"): self._units(["One line."],lambda values:values*2)
  with self.assertRaisesRegex(ValueError,"paragraph count"): self._units(["One\nTwo"],lambda values:["a","b","c"])

 def test_output_budget_error_splits_group_and_preserves_paragraph_order(self):
  from translation_executor import _translate_page_units
  page={"page":"63","source_heading":"","paragraphs":["A"*1000,"B"*1000],"captions":[],"footers":[]}
  calls=[]
  def translator(prompt):
   calls.append(prompt)
   payload=json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])
   if len(payload["pages"][0]["paragraphs"])>1:
    raise RuntimeError("Workers AI completion reached max_completion_tokens")
   return self.fake_translator(prompt)
  result=_translate_page_units(3,{"id":"a","title":"Article","author":"Writer"},page,translator)
  self.assertEqual(result["paragraphs"],["IT "+"A"*1000,"IT "+"B"*1000])
  self.assertEqual(len(calls),3)

 def test_output_budget_error_splits_long_single_paragraph(self):
  from translation_executor import _translate_page_units
  first="A"*700+"."; second="B"*700+"."
  page={"page":"64","source_heading":"","paragraphs":[first+" "+second],"captions":[],"footers":[]}
  calls=[]
  def translator(prompt):
   calls.append(prompt)
   payload=json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])
   text=payload["pages"][0]["paragraphs"][0] if payload["pages"][0]["paragraphs"] else ""
   if len(text)>1200:
    raise RuntimeError("Workers AI completion reached max_completion_tokens")
   return self.fake_translator(prompt)
  result=_translate_page_units(3,{"id":"a","title":"Article","author":"Writer"},page,translator)
  self.assertEqual(result["paragraphs"],["IT "+first+" IT "+second])
  self.assertEqual(len(calls),3)

 def test_review_batch_splits_only_when_output_budget_is_exceeded(self):
  from translation_executor import _review_page_batch
  entries=[]
  for page_id in ("7","8"):
   source={"page":page_id,"source_heading":"","paragraphs":["Source "+page_id],"captions":[],"footers":[]}
   record={"issue":3,"page":page_id,"source_file":"source.html","source_heading":"",
           "translation":"Traduzione "+page_id,"captions":[]}
   entries.append((source,record))
  calls=[]
  def reviewer(prompt):
   calls.append(prompt)
   if len(calls)==1:
    raise RuntimeError("Workers AI completion reached max_completion_tokens")
   return self.fake_reviewer(prompt)
  reviewed=_review_page_batch({"id":"a","title":"Article","author":"Writer"},entries,reviewer)
  self.assertEqual([item["page"] for item in reviewed],["7","8"])
  self.assertEqual(len(calls),5)

 def test_transport_failure_is_not_retried(self):
  from translation_executor import _translate_page_units
  page={"page":"62","source_heading":"","paragraphs":["Source paragraph."],"captions":[],"footers":[]}
  calls=[]
  def fail(prompt):
   calls.append(prompt)
   raise RuntimeError("provider unavailable")
  with self.assertRaisesRegex(RuntimeError,"provider unavailable"):
   _translate_page_units(3,{"id":"a","title":"Article","author":"Writer"},page,fail)
  self.assertEqual(len(calls),1)

 def test_multiple_pages_are_reviewed_as_one_bounded_batch(self):
  from translation_executor import _review_page_batch
  entries=[]
  for page_id in ("4","5"):
   source={"page":page_id,"source_heading":"","paragraphs":["Source "+page_id],"captions":[],"footers":[]}
   record={"issue":3,"page":page_id,"source_file":"source.html","source_heading":"",
           "translation":"Traduzione "+page_id,"captions":[]}
   entries.append((source,record))
  reviewed=_review_page_batch({"id":"a","title":"Article","author":"Writer"},entries,self.fake_reviewer)
  self.assertEqual([item["page"] for item in reviewed],["4","5"])



 def test_indexed_writer_text_blocks_are_reviewed_and_validated(self):
  from translation_executor import _review_page_batch,_validate_existing_record
  source={"page":"9","source_heading":"","paragraphs":["Source paragraph."],
          "paragraph_types":["p"],"captions":[],"footers":[]}
  record={"issue":3,"page":"9","source_file":"source.html","source_heading":"",
          "translation":"Paragrafo tradotto.","captions":[],
          "blocks":[{"type":"p","text":"Paragrafo tradotto."}]}
  _validate_existing_record(record,3,"source.html",source)
  reviewed=_review_page_batch({"id":"a","title":"Article","author":"Writer"},[(source,record)],self.fake_reviewer)[0]
  _validate_existing_record(reviewed,3,"source.html",source)
  self.assertEqual(reviewed["blocks"][0]["text"],"Paragrafo tradotto.")
  self.assertEqual(reviewed["translation"],"Paragrafo tradotto.")

 def test_existing_checkpoint_validates_empty_caption_slots_and_normalizes_heading(self):
  from translation_executor import _validate_existing_record
  source={"page":"9","source_heading":"Title Here","paragraphs":["Body"],"captions":["","Visible caption"]}
  record={"issue":3,"page":"9","source_file":"source.html","source_heading":"Title   Here",
          "translation":"Corpo","captions":["","Didascalia"]}
  _validate_existing_record(record,3,"source.html",source)
  record["captions"]=["Didascalia"]
  with self.assertRaisesRegex(ValueError,"caption checkpoint is incomplete"):
   _validate_existing_record(record,3,"source.html",source)

 def test_existing_issue3_checkpoints_match_and_issue11_partial_is_preserved(self):
  from translation_executor import _validate_existing_record, _legacy_footer_split, PREFIX_REPAIR_ALLOWLIST
  from translation_source import extract_issue_native_sources
  from indexed_translation_source import extract_issue_indexed_sources
  root=Path(__file__).resolve().parents[1]
  articles=extract_issue_native_sources(root,3)
  checked=0
  mismatches=[]
  for article in articles:
   for source in article["pages"]:
    path=root/f"content/it/issues/3/pages/{int(source['page']):03d}.json"
    if path.is_file():
     record=json.loads(path.read_text(encoding="utf-8"))
     try: _validate_existing_record(record,3,article["source_file"],source,allow_prefix_repair=(3,str(source["page"])) in PREFIX_REPAIR_ALLOWLIST)
     except ValueError as exc: mismatches.append(f"page {source['page']}: {exc}")
     checked+=1
  self.assertEqual(checked,37)
  self.assertEqual(mismatches,[])
  page41=json.loads((root/"content/it/issues/3/pages/041.json").read_text(encoding="utf-8"))
  source41=next(p for a in articles for p in a["pages"] if p["page"]=="41")
  self.assertIsNone(_legacy_footer_split(page41,source41))
  page56=json.loads((root/"content/it/issues/3/pages/056.json").read_text(encoding="utf-8"))
  page52=json.loads((root/"content/it/issues/3/pages/052.json").read_text(encoding="utf-8"))
  self.assertEqual(len(page52["translation"].split("\n\n")),8)
  self.assertNotIn("\\n\\n",page52["translation"])
  source56=next(p for a in articles for p in a["pages"] if p["page"]=="56")
  self.assertIsNone(_legacy_footer_split(page56,source56))
  page4=json.loads((root/"content/it/issues/3/pages/004.json").read_text(encoding="utf-8"))
  self.assertIn("Articolo di Paul Mandell",page4["translation"])
  self.assertEqual(page4["captions"],[])
  page43=json.loads((root/"content/it/issues/3/pages/043.json").read_text(encoding="utf-8"))
  self.assertTrue(page43["translation"].startswith("Articolo di Jordan Fox\n\n"))
  self.assertEqual(page43["captions"],[])
  article=next(item for item in extract_issue_indexed_sources(root,11) if any(str(p["page"])=="5" for p in item["pages"]))
  source=next(p for p in article["pages"] if str(p["page"])=="5")
  path=root/"content/it/issues/11/pages/005.json"
  original=path.read_bytes(); record=json.loads(original)
  with self.assertRaisesRegex(ValueError,"preserved partial checkpoint"):
   _validate_existing_record(record,11,article["source_file"],source)
  self.assertEqual(path.read_bytes(),original,"The existing partial issue 11 page must remain untouched.")

 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_related_titles_are_localized_without_changing_original_search_keys(self,audit,extract):
  audit.return_value={"candidate_issue":3}; extract.return_value=self.articles
  (self.root/"assets/data/index-related.js").write_text(
   '// Generated\nwindow.CINEFEX_RELATED={"3":{"0":{"f":["Star Wars"],"c":["Industrial Light & Magic"]}}};',encoding="utf-8")
  (self.root/"scripts/indexing/data").mkdir(parents=True)
  result=execute_issue(self.root,self.fake_translator,apply=True,reviewer=self.fake_reviewer)
  mapping=json.loads((self.root/"scripts/indexing/data/franchise-translations-it.json").read_text())
  related=json.loads((self.root/"assets/data/index-related.js").read_text().split("=",1)[1].strip().removesuffix(";"))
  self.assertEqual(result["related_new_count"],1)
  self.assertEqual(mapping["Star Wars"],"Star Wars")
  self.assertEqual(related["3"]["0"]["f"],["Star Wars"])
  self.assertEqual(related["3"]["0"]["f_it"],["Star Wars"])
 @patch("translation_executor.audit")
 def test_mock_executor_runs_full_real_issue3_without_writing(self,audit):
  audit.return_value={"candidate_issue":3}
  from translation_executor import execute_issue
  root=Path(__file__).resolve().parents[1]
  paths=["content/it/manifest.json","issues/3/data.js","assets/data/catalog.js",
         "assets/data/index-related.js","scripts/indexing/data/franchise-translations-it.json","issues/3/reading.js"]
  before={name:(root/name).read_bytes() for name in paths}
  def fake(prompt):
   if '"related_source_titles"' in prompt: return json.dumps({"titles":["Star Wars"]})
   if '"source_article_titles"' in prompt: return json.dumps({"titles":["Articolo IT 1","Articolo IT 2","Articolo IT 3"]})
   if '"source_titles"' in prompt: return json.dumps({"titles":["Titolo IT 1","Titolo IT 2","Titolo IT 3"]})
   source=json.loads(prompt.split("MATERIALE SORGENTE JSON:\n",1)[1])
   return json.dumps({"pages":[{"page":page["page"],
    "heading":("IT "+page["source_heading"]) if page["source_heading"] else "",
    "paragraphs":[("IT "+value) if value else "" for value in page["paragraphs"]],
    "captions":[("IT "+value) if value else "" for value in page["captions"]],
    "footers":[("IT "+value) if value else "" for value in page.get("footers",[])]}
    for page in source["pages"]]},ensure_ascii=False)
  result=execute_issue(root,fake,apply=False)
  self.assertEqual(result["candidate_issue"],3)
  self.assertEqual(result["existing_page_count"],37)
  self.assertEqual(result["source_page_count"],37,result)
  self.assertEqual(result["new_page_count"],0,result)
  self.assertEqual(result["updated_page_count"],0,result)
  self.assertEqual(result["footer_repair_count"],0,result)
  self.assertEqual(result["legacy_footer_migration_count"],0,result)
  self.assertEqual(result["repaired_page_count"],0,result)
  self.assertEqual(result["translator_calls"],0,result)
  self.assertEqual(result["article_title_new_count"],0)
  self.assertEqual(len(result["title_translations"]),7)
  self.assertEqual(result["related_new_count"],0)
  self.assertFalse(result["writes_performed"])
  self.assertEqual(before,{name:(root/name).read_bytes() for name in paths})
  self.assertFalse((root/"content/it/issues/3/pages/042.json").exists())
 def test_existing_footer_translation_is_additive(self):
  pages=self.root/"content/it/issues/3/pages"; pages.mkdir(parents=True)
  original={"issue":3,"page":"4","source_file":"issues/3/assets/source.html","source_heading":"TITLE","heading":"Titolo",
            "translation":"Testo già tradotto\n\nSecondo paragrafo già tradotto","captions":["A caption"]}
  target=pages/"004.json"; target.write_text(json.dumps(original),encoding="utf-8")
  with patch("translation_executor.extract_issue_native_sources",return_value=self.articles), patch("translation_executor.audit",return_value={"candidate_issue":3}):
   result=execute_issue(self.root,self.fake_translator,apply=True,reviewer=self.fake_reviewer)
  updated=json.loads(target.read_text(encoding="utf-8"))
  self.assertEqual(updated["translation"],original["translation"])
  self.assertEqual(updated["captions"],["A caption"])
  self.assertEqual(updated["footers"],["IT Footer source"])
  self.assertEqual(result["new_page_count"],0)
  self.assertEqual(result["repaired_page_count"],1)
  self.assertEqual(result["updated_page_count"],1)
  self.assertEqual(result["footer_repair_count"],1)

if __name__=="__main__": unittest.main()
