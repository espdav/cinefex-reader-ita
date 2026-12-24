import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import translation_pipeline


class TranslationPipelinePreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        pages = self.root / "content/it/issues/3/pages"
        pages.mkdir(parents=True)
        (pages / "004.json").write_text('{"page":"4"}', encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    @patch("translation_pipeline.extract_issue_native_sources")
    @patch("translation_pipeline.audit")
    def test_existing_pages_are_skipped_and_pending_pages_preserve_source_groups(
        self, audit, extract
    ):
        audit.return_value = {"candidate_issue": 3}
        extract.return_value = [{
            "article_id": "a",
            "source_file": "issues/3/assets/a.ReadingView.html",
            "pages": [
                {"page": "4", "paragraphs": ["already translated"], "captions": []},
                {"page": "5", "paragraphs": ["new source"], "captions": ["caption"]},
            ],
        }]
        result = translation_pipeline.prepare_issue(self.root)
        self.assertEqual(result["existing_page_count"], 1)
        self.assertEqual(result["source_page_count"], 2)
        self.assertEqual(result["pending_pages"], [{"article_id": "a", "page": "5"}])
        self.assertFalse(result["model_invoked"])
        self.assertFalse(result["writes_performed"])

    @patch("translation_pipeline.audit")
    def test_indexed_issues_fail_closed_without_native_fallback(self, audit):
        audit.return_value = {"candidate_issue": 11}
        with self.assertRaisesRegex(ValueError, "dedicated structured adapter"):
            translation_pipeline.prepare_issue(self.root)

    @patch("translation_pipeline.extract_issue_native_sources")
    @patch("translation_pipeline.audit")
    def test_duplicate_source_page_across_articles_is_rejected(self, audit, extract):
        audit.return_value = {"candidate_issue": 3}
        extract.return_value = [
            {"article_id": "a", "source_file": "a.html", "pages": [{"page": "5"}]},
            {"article_id": "b", "source_file": "b.html", "pages": [{"page": "5"}]},
        ]
        with self.assertRaisesRegex(ValueError, "duplicate source page"):
            translation_pipeline.prepare_issue(self.root)


if __name__ == "__main__":
    unittest.main()
