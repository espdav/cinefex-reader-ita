import json,os,tempfile,unittest
from unittest.mock import patch
import test_translation_executor as base
from translation_context import *
from translation_executor import execute_issue

BRIEF={"summary":"Sintesi","style":"tecnico","people":[{"name":"A","role":"regista"}],"works":[],"terms":[{"original":"model","italian":"modellino"}]}
class ContextTests(unittest.TestCase):
 setUp=base.ExecutorTests.setUp; tearDown=base.ExecutorTests.tearDown
 fake_translator=base.ExecutorTests.fake_translator; fake_reviewer=base.ExecutorTests.fake_reviewer
 @patch("translation_executor.extract_issue_native_sources")
 @patch("translation_executor.audit")
 def test_the_whole_article_is_read_once_and_every_page_receives_it(self,audit,extract):
  page={"page":"4","source_heading":"","paragraphs":["First."],"captions":[],"footers":[]}
  article=lambda i,pages:{"article_id":i,"source_file":"issues/3/assets/source.html","pages":pages}
  (self.root/"issues/3/reading.js").write_text('window.CINEFEX_READING={"articles":[{"id":"a","title":"One","author":"W"},{"id":"b","title":"Two","author":"W"}]};')
  extract.return_value=[article("a",[page,{**page,"page":"5","paragraphs":["Second.","Third."]}]),article("b",[{**page,"page":"6","paragraphs":["Sixth."]}])]
  audit.return_value={"candidate_issue":3}; seen=[]; reviews=[]; stop=[True]
  def translator(prompt):
   if '"source_article_titles"' in prompt: return json.dumps({"titles":["Uno","Due"]})
   seen.append(prompt); return self.fake_translator(prompt)
  def reviewer(prompt):
   if stop and '"page": "5"' in prompt: raise RuntimeError("quota")
   reviews.append(prompt); return self.fake_reviewer(prompt)
  with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{"CINEFEX_CHECKPOINT_DIR":folder}):
   with self.assertRaisesRegex(RuntimeError,"quota"): execute_issue(self.root,translator,apply=True,reviewer=reviewer)
   stop.clear(); execute_issue(self.root,translator,apply=True,reviewer=reviewer)
  briefs=[p for p in seen if "context_article" in p]; pages=[p for p in seen if "MATERIALE SORGENTE JSON" in p]
  self.assertEqual(len(briefs),2,"one reading for each article, also after a stop")
  for text in ("First.","Second.","Third."): self.assertIn(text,briefs[0])
  self.assertNotIn("Sixth.",briefs[0]); self.assertIn("modellino",briefs[1],"the terms chosen in the first article")
  self.assertEqual(len(pages),3); self.assertTrue(all("modellino" in p and "CONTESTO DELL'ARTICOLO" in p for p in pages))
  self.assertIn('"IT First."',pages[1]); self.assertNotIn("FINE DEL TESTO ITALIANO PRECEDENTE",pages[2],"another article")
  bilingual=[p for p in reviews if "REVISIONE BILINGUE" in p and '"pages"' in p]; self.assertTrue(bilingual and all("modellino" in p for p in bilingual))
  self.assertFalse(any("modellino" in p for p in reviews if "REVISIONE MONOLINGUE" in p),"the second review reads the Italian text only")
 def test_the_brief_is_checked_and_kept_short(self):
  self.assertEqual(parse_context_response("```json\n"+json.dumps(BRIEF)+"\n```"),BRIEF)
  loose={**BRIEF,"terms":[{"original":"x"},"no",*[{"original":f"term {i} "+"y"*90,"italian":"z"*90} for i in range(200)]]}
  brief=parse_context_response(json.dumps(loose)); self.assertLessEqual(len(json.dumps(brief,ensure_ascii=False)),MAX_BRIEF_CHARACTERS); self.assertTrue(brief["terms"][0]["original"].startswith("term 0"))
  for bad in ("no","[]","{}",json.dumps({"summary":"a","terms":"b"})):
   with self.assertRaises(ValueError): parse_context_response(bad)
 def test_one_repair_then_stop(self):
  pages=[{"paragraphs":["Text"]}]; answers=["bad",json.dumps(BRIEF)]
  self.assertEqual(read_article(4,{"title":"T"},pages,[],lambda p:answers.pop(0)),BRIEF)
  calls=[]
  with self.assertRaises(ValueError): read_article(4,{"title":"T"},pages,[],lambda p:calls.append(p) or "bad")
  self.assertEqual(len(calls),2)
 def test_a_very_long_article_is_read_in_parts_that_continue(self):
  calls=[]; read_article(4,{"title":"T"},[{"paragraphs":["a"*(MAX_SOURCE_CHARACTERS+10)]}],[],lambda p:calls.append(p) or json.dumps(BRIEF))
  self.assertEqual(len(calls),2); self.assertIn("PARTE PRECEDENTE",calls[1])
 def test_a_stopped_long_reading_continues_from_the_next_part(self):
  pages=[{"paragraphs":["a"*(MAX_SOURCE_CHARACTERS*2+10)]}]; saved=[]; calls=[]
  def stops(prompt):
   calls.append(prompt)
   if len(calls)==2: raise RuntimeError("quota")
   return json.dumps(BRIEF)
  with self.assertRaisesRegex(RuntimeError,"quota"): read_article(4,{"title":"T"},pages,[],stops,None,saved.append)
  self.assertEqual(len(saved),1); rest=[]
  self.assertEqual(read_article(4,{"title":"T"},pages,[],lambda p:rest.append(p) or json.dumps(BRIEF),saved[-1],saved.append),BRIEF)
  self.assertEqual(len(rest),2,"three parts: the first is not read again")
 def test_without_context_the_prompt_does_not_change(self):
  self.assertEqual(with_context("x MATERIALE SORGENTE JSON:\n{}",None),"x MATERIALE SORGENTE JSON:\n{}")
if __name__=="__main__": unittest.main()
