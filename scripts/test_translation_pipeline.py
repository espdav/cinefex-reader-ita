import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import translation_pipeline
from repository_copy import linked_repository

class PipelineTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
  pages=self.root/"content/it/issues/3/pages"; pages.mkdir(parents=True)
  (pages/"004.json").write_text('{"page":"4"}',encoding="utf-8")
  (self.root/"issues/3").mkdir(parents=True)
  (self.root/"issues/3/reading.js").write_text('window.CINEFEX_READING={"articles":[{"id":"a","title":"Article","author":"Writer"}]};',encoding="utf-8")
  (self.root/"issues/3/data.js").write_text('window.ISSUE={"stories":[{"title":"Story"}]};',encoding="utf-8")
  (self.root/"assets/data").mkdir(parents=True)
  (self.root/"assets/data/catalog.js").write_text('window.CATALOG=[{"issue":3,"stories":["Story"]}];',encoding="utf-8")
 def tearDown(self): self.tmp.cleanup()
 @patch("translation_pipeline._validate_existing_record",return_value=1)
 @patch("translation_pipeline.chunk_translation_pages",side_effect=lambda issue,article,pages:[pages])
 @patch("translation_pipeline.build_story_titles_prompt",return_value="titles")
 @patch("translation_pipeline.build_translation_prompt",return_value="prompt")
 @patch("translation_pipeline.extract_issue_native_sources")
 @patch("translation_pipeline.audit")
 def test_skips_existing_and_reports_pending(self,audit,extract,build_prompt,build_titles,chunker,validate):
  audit.return_value={"candidate_issue":3}
  extract.return_value=[{"article_id":"a","source_file":"issues/3/assets/a.html","pages":[
   {"page":"4","paragraphs":["old"],"captions":[]},{"page":"5","paragraphs":["new"],"captions":[]}]}]
  result=translation_pipeline.prepare_issue(self.root)
  self.assertEqual(result["pending_page_count"],1); self.assertEqual(result["pending_pages"],[{"article_id":"a","page":"5"}])
  self.assertEqual(result["work_units"][0]["prompt_characters"],6); self.assertEqual(result["story_count"],1)
  self.assertFalse(result["model_invoked"]); self.assertFalse(result["writes_performed"])
 @patch("translation_pipeline.plan_related_translations",return_value={"names":[],"missing":[],"mapping":{},"prompt":""})
 @patch("translation_pipeline.build_article_titles_prompt",return_value="article titles")
 @patch("translation_pipeline.chunk_translation_pages",side_effect=lambda issue,article,pages:[pages])
 @patch("translation_pipeline.build_story_titles_prompt",return_value="titles")
 @patch("translation_pipeline.build_translation_prompt",return_value="prompt")
 @patch("translation_pipeline.extract_issue_native_sources")
 @patch("translation_pipeline.audit")
 def test_reports_footer_only_updates_for_existing_pages(self,audit,extract,build_prompt,build_titles,chunker,build_article_titles,related):
  audit.return_value={"candidate_issue":3}
  extract.return_value=[{"article_id":"a","source_file":"issues/3/assets/a.html","pages":[
   {"page":"4","paragraphs":["old"],"captions":[],"footers":["Biography"]},
   {"page":"5","paragraphs":["new"],"captions":[],"footers":[]}]}]
  (self.root/"content/it/issues/3/pages/004.json").write_text(json.dumps({
   "issue":3,"page":"4","source_file":"issues/3/assets/a.html","source_heading":"",
   "translation":"old","captions":[]}),encoding="utf-8")
  result=translation_pipeline.prepare_issue(self.root)
  self.assertEqual(result["pending_page_count"],1)
  self.assertEqual(result["pending_footer_count"],1)
  self.assertEqual(result["footer_work_units"][0]["pages"],["4"])

 @patch("translation_pipeline.extract_issue_indexed_sources")
 @patch("translation_pipeline.audit")
 def test_indexed_issues_call_dedicated_adapter(self,audit,extract):
  audit.return_value={"candidate_issue":11}
  (self.root/"issues/11").mkdir(parents=True)
  (self.root/"issues/11/reading.js").write_text('window.CINEFEX_READING={"articles":[{"id":"a"}]};',encoding="utf-8")
  (self.root/"issues/11/data.js").write_text('window.ISSUE={"stories":[{"title":"Story"}]};',encoding="utf-8")
  extract.return_value=[]
  with self.assertRaisesRegex(ValueError,"no translatable source pages"): translation_pipeline.prepare_issue(self.root)
  extract.assert_called_once_with(self.root,11)
 @patch("translation_pipeline.plan_related_translations",return_value={"names":[],"missing":[],"mapping":{},"prompt":""})
 @patch("translation_pipeline._footer_translations_complete",return_value=True)
 @patch("translation_pipeline._validate_existing_record",return_value=1)
 @patch("translation_pipeline.extract_issue_native_sources")
 @patch("translation_pipeline.audit")
 def test_prepares_retroactive_review_only_issue(self,audit,extract,validate,footers,related):
  audit.return_value={"candidate_issue":1}
  (self.root/"issues/1").mkdir(parents=True)
  (self.root/"issues/1/reading.js").write_text('window.CINEFEX_READING={"issue":1,"articles":[{"id":"a","title":"Article"}]};',encoding="utf-8")
  (self.root/"issues/1/data.js").write_text('window.ISSUE={"issue":1,"stories":[{"title":"Story"}]};',encoding="utf-8")
  catalog_text=(self.root/"assets/data/catalog.js").read_text(encoding="utf-8")
  catalog=json.loads(catalog_text.split("=",1)[1].strip().removesuffix(";"))
  catalog.append({"issue":1,"stories":["Story"]})
  (self.root/"assets/data/catalog.js").write_text("window.CATALOG="+json.dumps(catalog)+";",encoding="utf-8")
  manifest={"issues":{"1":{"editorial_review_complete":False}}}
  (self.root/"content/it/manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
  pages=self.root/"content/it/issues/1/pages"; pages.mkdir(parents=True)
  (pages/"001.json").write_text(json.dumps({"issue":1,"page":"1","source_file":"source.html","source_heading":"","translation":"Testo","captions":[]}),encoding="utf-8")
  extract.return_value=[{"article_id":"a","source_file":"source.html","pages":[{"page":"1","source_heading":"","paragraphs":["Source"],"captions":[],"footers":[]}]}]
  result=translation_pipeline.prepare_issue(self.root)
  self.assertEqual(result["candidate_issue"],1)
  self.assertTrue(result["retroactive_review_only"])
  self.assertEqual(result["pending_page_count"],0)
  self.assertEqual(result["work_units"],[])
  self.assertFalse(result["model_invoked"])
  self.assertFalse(result["writes_performed"])
  (pages/"002.json").write_text("Unauthorized OCR-derived record body must not be read",encoding="utf-8")
  blocked=translation_pipeline.prepare_issue(self.root)
  self.assertTrue(blocked["blocked_from_translation"])
  self.assertTrue(blocked["source_coverage_blocked"])
  self.assertFalse(blocked["model_invoked"])
  self.assertFalse(blocked["writes_performed"])

 @patch("translation_pipeline.extract_issue_native_sources")
 @patch("translation_pipeline.audit")
 def test_duplicate_page_is_rejected(self,audit,extract):
  audit.return_value={"candidate_issue":3}
  extract.return_value=[{"article_id":"a","source_file":"a.html","pages":[{"page":"5","paragraphs":["x"],"captions":[]}]},
                        {"article_id":"b","source_file":"b.html","pages":[{"page":"5","paragraphs":["x"],"captions":[]}]}]
  (self.root/"issues/3/reading.js").write_text('window.CINEFEX_READING={"articles":[{"id":"a"},{"id":"b"}]};',encoding="utf-8")
  with self.assertRaisesRegex(ValueError,"duplicate source page"): translation_pipeline.prepare_issue(self.root)

 @patch("translation_pipeline.audit")
 def test_prepares_real_interactive_issue127_without_side_effects(self,audit):
  audit.return_value={"candidate_issue":127}
  root=linked_repository(self.root/"real")
  result=translation_pipeline.prepare_issue(root)
  self.assertEqual(result["candidate_issue"],127)
  self.assertGreater(result["pending_page_count"],0)
  self.assertTrue(any("." in page["page"] for page in result["pending_pages"]))
  self.assertGreater(result["article_title_count"],0)
  self.assertFalse(result["model_invoked"])
  self.assertFalse(result["writes_performed"])

 @patch("translation_pipeline.audit")
 def test_prepares_real_mank_issue172_without_side_effects(self,audit):
  audit.return_value={"candidate_issue":172}
  root=linked_repository(self.root/"real")
  result=translation_pipeline.prepare_issue(root)
  self.assertEqual(result["candidate_issue"],172)
  self.assertGreater(result["pending_page_count"],0)
  self.assertTrue(any(page["page"].startswith("15.") for page in result["pending_pages"]))
  self.assertGreater(result["article_title_count"],0)
  self.assertFalse(result["model_invoked"])
  self.assertFalse(result["writes_performed"])

 def test_the_pipeline_prepares_the_next_issue_whatever_has_been_set_aside(self):
  done=lambda last:{n:{"translation_complete":True} for n in range(3,last+1)}
  for name,states,expected in (("in order",done(10),11),("a page set aside",{**done(10),10:{"pending_pages":{"53":5}}},11),("titles set aside",{**done(11),11:{"pending_titles":5}},12),
                               ("after the sequence",{**done(172),11:{"pending_titles":5}},11)):
   with self.subTest(name):
    root=linked_repository(self.root/name,states); result=translation_pipeline.prepare_issue(root)
    self.assertEqual(result["candidate_issue"],expected); self.assertFalse(result["source_coverage_blocked"]); self.assertFalse(result["model_invoked"]); self.assertFalse(result["writes_performed"])

 def test_a_sentence_changed_in_a_document_is_only_a_warning(self):
  root=linked_repository(self.root/"real",{n:{"translation_complete":True} for n in range(3,11)})
  for name in ("AGENTS.md","ROADMAP.md","CHANGELOG.md"): (root/name).write_text("Rewritten",encoding="utf-8")
  self.assertEqual(translation_pipeline.prepare_issue(root)["candidate_issue"],11)
  import translation_agent
  self.assertGreaterEqual(len(translation_agent.audit(root)["document_warnings"]),3)

 def test_every_issue_passes_the_preflight_before_its_turn_comes(self):
  root=linked_repository(self.root/"real")
  for issue in range(3,173):
   with self.subTest(issue=issue),patch("translation_pipeline.audit",return_value={"candidate_issue":issue}):
    self.assertGreater(translation_pipeline.prepare_issue(root)["source_page_count"],0)

if __name__=="__main__": unittest.main()
