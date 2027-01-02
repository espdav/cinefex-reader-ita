import json,tempfile,unittest
from pathlib import Path
from translation_related import plan_related_translations,build_related_changes
from translation_prompt import build_related_titles_prompt,parse_related_titles_response

class RelatedTranslationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
  (self.root/"assets/data").mkdir(parents=True); (self.root/"scripts/indexing/data").mkdir(parents=True)
  (self.root/"assets/data/index-related.js").write_text(
   '// Generated\nwindow.CINEFEX_RELATED={"3":{"0":{"f":["Star Wars","The Fly"],"c":["ILM"]}}};',encoding="utf-8")
  (self.root/"scripts/indexing/data/franchise-translations-it.json").write_text('{"Star Wars":"Star Wars"}',encoding="utf-8")
 def tearDown(self): self.tmp.cleanup()
 def test_plan_only_missing_related_names(self):
  plan=plan_related_translations(self.root,3)
  self.assertEqual(plan["names"],["Star Wars","The Fly"])
  self.assertEqual(plan["missing"],["The Fly"])
  self.assertIn("related_source_titles",plan["prompt"])
 def test_parser_preserves_star_wars_and_rejects_bad_values(self):
  self.assertEqual(parse_related_titles_response('{"titles":["Star Wars","La mosca"]}',["Star Wars","The Fly"]),["Star Wars","La mosca"])
  # Names and technical terms are put back: an answer that changes them must not stop the issue.
  self.assertEqual(parse_related_titles_response('{"titles":["Guerre stellari","Roberto Zemeckis","Cattura movimento"]}',["Star Wars","Robert Zemeckis","Motion capture"]),["Star Wars","Robert Zemeckis","Motion capture"])
  with self.assertRaisesRegex(ValueError,"Long dash"): parse_related_titles_response('{"titles":["Star Wars","Titolo – altro"]}',["Star Wars","The Fly"])
 def test_reviewed_correction_can_replace_existing_franchise_label(self):
  mapping_path=self.root/"scripts/indexing/data/franchise-translations-it.json"
  mapping_path.write_text('{"Star Wars":"Star Wars","The Fly":"La mosca"}',encoding="utf-8")
  changes=build_related_changes(self.root,{"Star Wars":"Star Wars","The Fly":"La mosca (rivista)"},allow_existing_overwrite=True)
  mapping=json.loads(changes["scripts/indexing/data/franchise-translations-it.json"])
  self.assertEqual(mapping["Star Wars"],"Star Wars")
  self.assertEqual(mapping["The Fly"],"La mosca (rivista)")
 def test_changes_keep_original_search_names_and_add_italian_labels(self):
  changes=build_related_changes(self.root,{"The Fly":"La mosca"})
  mapping=json.loads(changes["scripts/indexing/data/franchise-translations-it.json"])
  related=json.loads(changes["assets/data/index-related.js"].decode("utf-8").split("=",1)[1].strip().removesuffix(";"))
  self.assertEqual(mapping["The Fly"],"La mosca")
  self.assertEqual(related["3"]["0"]["f"],["Star Wars","The Fly"])
  self.assertEqual(related["3"]["0"]["f_it"],["Star Wars","La mosca"])
if __name__=="__main__": unittest.main()
