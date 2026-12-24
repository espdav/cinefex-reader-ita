import json,tempfile,unittest
from pathlib import Path
from translation_writer import build_page_record,write_translation_records

class WriterTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
  self.article={"id":"1","author":"Author"}; self.source_file="assets/data/search/text/11.js"
 def tearDown(self): self.tmp.cleanup()
 def test_preserves_indexed_heading_block_type_and_class(self):
  source={"page":"5","source_heading":"","paragraphs":["first","heading"],"paragraph_types":["p","h2"],"paragraph_classes":["","question"],"captions":["","source"]}
  translated={"page":"5","heading":"","paragraphs":["primo","titolo"],"captions":["","didascalia"]}
  record=build_page_record(11,self.article,self.source_file,source,translated)
  self.assertEqual(record["blocks"],[{"type":"p","text":"primo"},{"type":"h2","text":"titolo","class":"question"}])
  self.assertEqual(record["captions"],["","didascalia"])
 def test_footer_only_page_is_full_page_translation(self):
  source={"page":"7","source_heading":"","paragraphs":[],"captions":[],"footers":["Author biography"]}
  translated={"page":"7","heading":"","paragraphs":[],"captions":[],"footers":["Biografia dell'autore"]}
  record=build_page_record(3,self.article,self.source_file,source,translated)
  self.assertEqual(record["translation_status"],"full_page_translation")
  self.assertEqual(record["footers"],["Biografia dell'autore"])

 def test_caption_only_page(self):
  source={"page":"9","source_heading":"","paragraphs":[],"captions":["caption"],"footers":[]}
  translated={"page":"9","heading":"","paragraphs":[],"captions":["didascalia"],"footers":[]}
  self.assertEqual(build_page_record(3,self.article,self.source_file,source,translated)["translation_status"],"caption_translation")
 def test_rejects_empty_or_invented_caption(self):
  source={"page":"9","source_heading":"","paragraphs":[],"captions":["caption"]}
  translated={"page":"9","heading":"","paragraphs":[],"captions":[""]}
  with self.assertRaises(ValueError): build_page_record(3,self.article,self.source_file,source,translated)
  source["captions"]=[""]; translated["captions"]=["invented"]
  with self.assertRaises(ValueError): build_page_record(3,self.article,self.source_file,source,translated)
 def test_decimal_reader_page_reference_uses_reader_filename(self):
  source=[{"page":"17.1","source_heading":"","paragraphs":["source"],"captions":[],"footers":[]}]
  translated=[{"page":"17.1","heading":"","paragraphs":["traduzione"],"captions":[],"footers":[]}]
  paths=write_translation_records(self.root,127,self.article,"issues/127/assets/readingView1.html",source,translated)
  self.assertEqual(paths[0].name,"17.1.json")
  self.assertEqual(json.loads(paths[0].read_text())["page"],"17.1")

 def test_non_overwriting_write(self):
  source=[{"page":"42","source_heading":"","paragraphs":["text"],"captions":[]}]
  translated=[{"page":"42","heading":"","paragraphs":["testo"],"captions":[]}]
  paths=write_translation_records(self.root,3,self.article,"issues/3/assets/source.html",source,translated)
  self.assertEqual(json.loads(paths[0].read_text())["translation"],"testo")
  with self.assertRaises(FileExistsError): write_translation_records(self.root,3,self.article,"issues/3/assets/source.html",source,translated)
if __name__=="__main__": unittest.main()
