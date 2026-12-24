import unittest
from translation_summary import render_title_summary

class TranslationSummaryTests(unittest.TestCase):
 def test_renders_story_article_and_related_title_pairs(self):
  report={"candidate_issue":127,"title_translations":[
   {"type":"storia","original":"The Last Starfighter","italiano":"Giochi stellari"},
   {"type":"articolo","original":"Behind the Camera","italiano":"Dietro la macchina da presa"},
   {"type":"correlata","original":"Visual Effects","italiano":"Effetti visivi"}]}
  summary=render_title_summary(report)
  self.assertIn("Cinefex 127",summary)
  self.assertIn("The Last Starfighter",summary)
  self.assertIn("Giochi stellari",summary)
  self.assertIn("Dietro la macchina da presa",summary)
  self.assertIn("Effetti visivi",summary)
 def test_escapes_markdown_table_separators(self):
  report={"candidate_issue":3,"title_translations":[{"type":"articolo","original":"A | B","italiano":"C | D"}]}
  summary=render_title_summary(report)
  self.assertIn("A \\| B",summary)
  self.assertIn("C \\| D",summary)
 def test_rejects_incomplete_title_report(self):
  for report in ({},{"candidate_issue":3,"title_translations":[]},{"candidate_issue":3,"title_translations":[{"type":"storia","original":"x"}]}):
   with self.assertRaises(ValueError): render_title_summary(report)
if __name__=="__main__": unittest.main()
