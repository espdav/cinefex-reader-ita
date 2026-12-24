import json,tempfile,unittest,zlib
from pathlib import Path
from indexed_translation_source import extract_issue_indexed_sources

class IndexedSourceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
  (self.root/"issues/11").mkdir(parents=True); (self.root/"assets/data/search/text").mkdir(parents=True)
  self.text="Alpha paragraph. Beta caption. Heading."
  crc=zlib.crc32(self.text.encode())
  cfg={"issue":11,"articles":[{"id":"1","format":"indexed","title":"Article","author":"Writer","indices":[0],"startRef":"5","refs":["5"],"indexCrc":{"5":crc},
    "blocks":[{"type":"p","ref":"5","parts":[{"index":"5","start":0,"end":16}]},
              {"type":"figure","ref":"5","parts":[{"index":"5","start":17,"end":30}]},
              {"type":"h2","ref":"5","parts":[{"index":"5","start":31,"end":39}]}]}]}
  (self.root/"issues/11/reading.js").write_text("window.CINEFEX_READING="+json.dumps(cfg)+";",encoding="utf-8")
  (self.root/"issues/11/data.js").write_text('window.ISSUE={"pages":[{"ref":"5","title":"Page title"}]};',encoding="utf-8")
  index={"pages":[["5","Article",self.text]]}
  (self.root/"assets/data/search/text/11.js").write_text('CinefexSearchData.register("text/11",'+json.dumps(index)+");",encoding="utf-8")
 def tearDown(self): self.tmp.cleanup()
 def test_extracts_paragraphs_heading_and_figure_caption(self):
  article=extract_issue_indexed_sources(self.root,11)[0]
  page=article["pages"][0]
  self.assertEqual(page["source_heading"],"Page title")
  self.assertEqual(page["paragraphs"],["Alpha paragraph.","Heading."])
  self.assertEqual(page["paragraph_types"],["p","h2"])
  self.assertEqual(page["captions"],["Beta caption."])
  self.assertEqual(article["source_file"],"assets/data/search/text/11.js")
 def test_rejects_issue_outside_indexed_range(self):
  with self.assertRaisesRegex(ValueError,"restricted"): extract_issue_indexed_sources(self.root,10)
 def test_real_issue_11_mapping_extracts_existing_indexed_source(self):
  root=Path(__file__).resolve().parents[1]
  articles=extract_issue_indexed_sources(root,11)
  self.assertEqual(len(articles),2)
  self.assertTrue(all(article["pages"] for article in articles))
  self.assertTrue(any(page["source_heading"]=="E.T." for article in articles for page in article["pages"]))
if __name__=="__main__": unittest.main()
