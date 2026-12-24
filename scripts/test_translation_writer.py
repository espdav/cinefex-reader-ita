import json
import tempfile
import unittest
from pathlib import Path

from translation_writer import build_page_record, write_translation_records


class TranslationWriterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.article = {"id": "1", "author": "Example Author"}
        self.source_file = "issues/3/assets/1.ReadingView.html"

    def tearDown(self):
        self.temp.cleanup()

    def test_builds_title_page_with_heading_and_unchanged_byline(self):
        source = {"page": "4", "source_heading": "ORIGINAL TITLE",
                  "paragraphs": ["one", "two"], "captions": []}
        translated = {"page": "4", "heading": "Titolo italiano",
                      "paragraphs": ["uno", "due"], "captions": []}
        record = build_page_record(3, self.article, self.source_file, source, translated)
        self.assertEqual(record["heading"], "Titolo italiano")
        self.assertEqual(record["byline"], "Example Author")
        self.assertEqual(record["translation"], "uno\n\ndue")
        self.assertEqual(record["source_heading"], "ORIGINAL TITLE")
        self.assertEqual(record["translation_status"], "full_page_translation")

    def test_caption_only_page_uses_caption_translation(self):
        source = {"page": "9", "source_heading": "", "paragraphs": [], "captions": ["source caption"]}
        translated = {"page": "9", "heading": "", "paragraphs": [], "captions": ["didascalia"]}
        record = build_page_record(3, self.article, self.source_file, source, translated)
        self.assertNotIn("heading", record)
        self.assertNotIn("byline", record)
        self.assertEqual(record["translation"], "")
        self.assertEqual(record["captions"], ["didascalia"])
        self.assertEqual(record["translation_status"], "caption_translation")

    def test_writes_valid_json_records(self):
        source = [{"page": "42", "source_heading": "", "paragraphs": ["text"], "captions": []}]
        translated = [{"page": "42", "heading": "", "paragraphs": ["testo"], "captions": []}]
        paths = write_translation_records(self.root, 3, self.article, self.source_file, source, translated)
        self.assertEqual(paths[0].name, "042.json")
        payload = json.loads(paths[0].read_text(encoding="utf-8"))
        self.assertEqual(payload["translation"], "testo")
        self.assertEqual(payload["source_file"], self.source_file)

    def test_refuses_to_overwrite_existing_record(self):
        directory = self.root / "content/it/issues/3/pages"
        directory.mkdir(parents=True)
        existing = directory / "042.json"
        existing.write_text('{"keep":true}', encoding="utf-8")
        source = [{"page": "42", "source_heading": "", "paragraphs": ["text"], "captions": []}]
        translated = [{"page": "42", "heading": "", "paragraphs": ["testo"], "captions": []}]
        with self.assertRaises(FileExistsError):
            write_translation_records(self.root, 3, self.article, self.source_file, source, translated)
        self.assertEqual(existing.read_text(encoding="utf-8"), '{"keep":true}')

    def test_rejects_mismatched_page_or_block_counts(self):
        source = {"page": "42", "source_heading": "", "paragraphs": ["a", "b"], "captions": []}
        translated = {"page": "43", "heading": "", "paragraphs": ["uno"], "captions": []}
        with self.assertRaises(ValueError):
            build_page_record(3, self.article, self.source_file, source, translated)

    def test_rejects_unsafe_source_path(self):
        source = [{"page": "42", "source_heading": "", "paragraphs": ["text"], "captions": []}]
        translated = [{"page": "42", "heading": "", "paragraphs": ["testo"], "captions": []}]
        with self.assertRaises(ValueError):
            write_translation_records(self.root, 3, self.article, "../outside.html", source, translated)


if __name__ == "__main__":
    unittest.main()
