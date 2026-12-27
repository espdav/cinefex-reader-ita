import json
import unittest
from translation_prompt import (missing_vfx_terms,build_translation_prompt,parse_translation_response,chunk_translation_pages,
 build_story_titles_prompt,parse_story_titles_response,build_article_titles_prompt,parse_article_titles_response,
 build_related_titles_prompt,parse_related_titles_response)

class TranslationPromptTests(unittest.TestCase):
 def setUp(self):
  self.source=[{"page":"4","source_heading":"TITLE","paragraphs":["First.","Second."],"captions":["Caption."],"footers":["Footer."]},
               {"page":"5","source_heading":"","paragraphs":["Third."],"captions":[],"footers":[]} ]
  self.output={"pages":[{"page":"4","heading":"TITOLO","paragraphs":["Primo.","Secondo."],"captions":["Didascalia."],"footers":["Footer tradotto."]},
                        {"page":"5","heading":"","paragraphs":["Terzo."],"captions":[],"footers":[]}]}
 def test_prompt_requires_exact_structural_coverage_and_keeps_captions_separate(self):
  prompt=build_translation_prompt(3,{"id":"1","title":"Article","author":"Author"},self.source)
  self.assertIn("Star Wars deve restare sempre Star Wars",prompt)
  self.assertIn('"captions"',prompt); self.assertIn('"paragraphs"',prompt); self.assertIn('"footers"',prompt)
  self.assertIn("Non unire né dividere elementi",prompt)
 def test_validates_structural_translation_payload(self):
  result=parse_translation_response(json.dumps(self.output,ensure_ascii=False),self.source)
  self.assertEqual(result[0]["captions"],["Didascalia."]); self.assertEqual(result[1]["heading"],"")
 def test_accepts_single_json_code_fence_but_no_extra_prose(self):
  fenced="\x60\x60\x60json\n"+json.dumps(self.output,ensure_ascii=False)+"\n\x60\x60\x60"
  self.assertEqual(len(parse_translation_response(fenced,self.source)),2)
  with self.assertRaisesRegex(ValueError,"strict JSON"):
   parse_translation_response("Ecco la traduzione:\n"+json.dumps(self.output),self.source)
 def test_rejects_missing_paragraphs_captions_and_reordered_pages(self):
  broken=json.loads(json.dumps(self.output)); broken["pages"][0]["paragraphs"].pop()
  with self.assertRaisesRegex(ValueError,"paragraph count"): parse_translation_response(json.dumps(broken),self.source)
  broken=json.loads(json.dumps(self.output)); broken["pages"][0]["captions"]=[]
  with self.assertRaisesRegex(ValueError,"caption count"): parse_translation_response(json.dumps(broken),self.source)
  broken=json.loads(json.dumps(self.output)); broken["pages"].reverse()
  with self.assertRaisesRegex(ValueError,"page order"): parse_translation_response(json.dumps(broken),self.source)
 def test_vfx_terms_are_preserved_and_literal_translations_are_rejected(self):
  source=[{"page":"4","source_heading":"","paragraphs":["The motion capture team used mocap."],"captions":[],"footers":[]}]
  valid={"pages":[{"page":"4","heading":"","paragraphs":["Il team motion capture ha usato mocap."],"captions":[],"footers":[]}]}
  self.assertEqual(parse_translation_response(json.dumps(valid),source)[0]["paragraphs"][0],valid["pages"][0]["paragraphs"][0])
  invalid={"pages":[{"page":"4","heading":"","paragraphs":["Il team di cattura movimento ha usato mocap."],"captions":[],"footers":[]}]}
  with self.assertRaisesRegex(ValueError,"motion capture"):
   parse_translation_response(json.dumps(invalid),source)
  prompt=build_translation_prompt(3,{"id":"1","title":"Article","author":"Author"},source)
  self.assertIn("motion capture",prompt)
  self.assertIn("mocap",prompt)
 def test_vfx_variants_context_and_literal_translations(self):
  for source,value,missing in (("Two matte paintings and wire removals.","Due matte painting e wire removal.",[]),("Two matte paintings.","Due fondali dipinti.",["matte painting"]),
    ("A motion-controlled camera.","Una camera in motion control.",[]),("A motion-control rig.","Un sistema di controllo del movimento.",["motion control"]),
    ("The bluescreen, a blue screen.","Il bluescreen.",[]),("On bluescreen and bluescreen.","Su bluescreen e su schermo blu.",["bluescreen"]),("Greenscreens.","Schermi verdi.",["greenscreen"]),
    ("A CG bull. The CG team.","Un toro in CG.",[]),("CG bull","Toro in CGI",[]),("A CG bull.","Un toro in computer grafica.",["CG"]),("The CGI bull.","Il toro in CG.",["CGI"]),
    ("Three matte painters.","Tre artisti matte painting.",[]),("Three matte painters.","Tre pittori.",["matte painter"]),
    ("Meade's rendering of the city.","Il disegno di Mead della città.",[]),("A garbage matte.","Una maschera di scarto.",[]),("A garbage matte.","Un garbage matte.",[])):
   self.assertEqual(missing_vfx_terms(source,value),missing,value)
  prompt=build_translation_prompt(3,{"id":"1","title":"Article","author":"Author"},[{"page":"4","source_heading":"","paragraphs":["A"],"captions":[],"footers":[]}])
  self.assertIn("quando significa disegno",prompt)

 def test_vfx_terms_are_preserved_in_all_title_metadata_prompts_and_parsers(self):
  for build,parse in ((build_story_titles_prompt,parse_story_titles_response),
                      (build_article_titles_prompt,parse_article_titles_response),
                      (build_related_titles_prompt,parse_related_titles_response)):
   prompt=build(3,["motion capture"])
   self.assertIn("motion capture",prompt)
   self.assertEqual(parse(json.dumps({"titles":["motion capture"]}),["motion capture"]),["motion capture"])
   with self.assertRaisesRegex(ValueError,"motion capture"):
    parse(json.dumps({"titles":["cattura movimento"]}),["motion capture"])
 def test_page_chunking_never_splits_pages_and_respects_character_limit(self):
  pages=[{"page":str(i),"source_heading":"","paragraphs":["x"*11000],"captions":[]} for i in range(1,5)]
  article={"id":"a","title":"A","author":"B"}
  chunks=chunk_translation_pages(3,article,pages,max_characters=14000)
  self.assertGreater(len(chunks),1)
  self.assertEqual([p["page"] for chunk in chunks for p in chunk],["1","2","3","4"])
  self.assertTrue(all(len(build_translation_prompt(3,article,chunk))<=14000 for chunk in chunks))
 def test_single_oversized_page_fails_closed(self):
  with self.assertRaisesRegex(ValueError,"exceeds"):
   chunk_translation_pages(3,{"id":"a","title":"A","author":"B"},
    [{"page":"1","source_heading":"","paragraphs":["x"*30000],"captions":[]}])
if __name__=="__main__": unittest.main()
