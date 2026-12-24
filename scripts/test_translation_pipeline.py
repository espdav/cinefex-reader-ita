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

    @patch("translation_pipeline.build_story_titles_prompt", return_value="titles")
    @patch("translation_pipeline.build_translation_prompt", return_value="translation")
    @patch("translation_pipeline.load_assignment")
    @patch("translation_pipeline.extract_issue_native_sources")
    @patch("translation_pipeline.audit")
    def test_builds_article_work_units_and_skips_existing_pages(
        self, audit, extract, load, translation_prompt, titles_prompt
    ):
        audit.return_value = {"candidate_issue": 3}
        extract.return_value = [{
            "article_id": "a",
            "source_file": "issues/3/assets/a.ReadingView.html",
            "pages": [
                {"page": "4", "paragraphs": ["existing"], "captions": []},
                {"page": "5", "paragraphs": ["new"], "captions": []},
            ],
        }]
        load.side_effect = [
            {"articles": [{"id": "a", "title": "Article", "author": "Writer"}]},
            {"issue": 3, "stories": [{"title": "Story"}]},
            [{"issue": 3, "stories": ["Story"]}],
        ]
        result = translation_pipeline.prepare_issue(self.root)
        self.assertEqual(result["existing_page_count"], 1)
        self.assertEqual(result["pending_pages"], ["5"])
        self.assertEqual(result["work_units"][0]["article_id"], "a")
        self.assertEqual(result["story_title_count"], 1)
        self.assertFalse(result["model_invoked"])
        self.assertFalse(result["writes_performed"])
        translation_prompt.assert_called_once()
        titles_prompt.assert_called_once()

    @patch("translation_pipeline.audit")
    def test_indexed_issues_fail_closed_without_native_fallback(self, audit):
        audit.return_value = {"candidate_issue": 11}
        with self.assertRaisesRegex(ValueError, "dedicated structured adapter"):
            translation_pipeline.prepare_issue(self.root)

    @patch("translation_pipeline.build_story_titles_prompt", return_value="titles")
    @patch("translation_pipeline.load_assignment")
    @patch("translation_pipeline.extract_issue_native_sources")
    @patch("translation_pipeline.audit")
    def test_rejects_duplicate_source_page_across_articles(self, audit, extract, load, titles):
        audit.return_value = {"candidate_issue": 3}
        extract.return_value = [
            {"article_id": "a", "source_file": "a.html", "pages": [{"page": "5"}]},
            {"article_id": "b", "source_file": "b.html", "pages": [{"page": "5"}]},
        ]
        load.side_effect = [
            {"articles": [{"id": "a"}, {"id": "b"}]},
            {"issue": 3, "stories": [{"title": "Story"}]},
            [{"issue": 3, "stories": ["Story"]}],
        ]
        with self.assertRaisesRegex(ValueError, "duplicate source page"):
            translation_pipeline.prepare_issue(self.root)


if __name__ == "__main__":
    unittest.main()
