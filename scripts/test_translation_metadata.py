import json
import tempfile
import unittest
from pathlib import Path

from translation_metadata import apply_story_title_translations, apply_article_title_translations, apply_reader_localization_scripts


class StoryMetadataTranslationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.issue_path = self.root / "data.js"
        self.catalog_path = self.root / "catalog.js"
        self.reading_path = self.root / "reading.js"
        self.reading_path.write_text('window.CINEFEX_READING=' + json.dumps({
            "issue":3,"articles":[{"id":"a","title":"The Empire Strikes Back"},
                                  {"id":"b","title":"Making Beaches Out of Grains of Sand"}]
        },separators=(",",":")) + ';',encoding="utf-8")
        self.issue_path.write_text(
            'window.ISSUE=' + json.dumps({
                "issue": 3,
                "stories": [
                    {"title": "The Empire Strikes Back", "article": 3},
                    {"title": "Walter Murch", "article": 41},
                ],
            }, separators=(",", ":")) + ';',
            encoding="utf-8",
        )
        self.catalog_path.write_text(
            'window.CATALOG=' + json.dumps([
                {"issue": 3, "stories": ["The Empire Strikes Back", "Walter Murch"]},
                {"issue": 4, "stories": ["Outland"]},
            ], separators=(",", ":")) + ';',
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_updates_article_titles_in_reading_metadata(self):
        titles=["L'Impero colpisce ancora","Creare spiagge con granelli di sabbia"]
        self.assertTrue(apply_article_title_translations(self.reading_path,3,titles))
        reading=json.loads(self.reading_path.read_text(encoding="utf-8")[len("window.CINEFEX_READING="):-1])
        self.assertEqual([x["title_it"] for x in reading["articles"]],titles)
        self.assertFalse(apply_article_title_translations(self.reading_path,3,titles))

    def test_refuses_partial_or_conflicting_article_title_overwrite(self):
        titles=["L'Impero colpisce ancora","Creare spiagge con granelli di sabbia"]
        apply_article_title_translations(self.reading_path,3,titles)
        before=self.reading_path.read_text(encoding="utf-8")
        with self.assertRaises(ValueError):
            apply_article_title_translations(self.reading_path,3,["Titolo diverso",titles[1]])
        self.assertEqual(self.reading_path.read_text(encoding="utf-8"),before)

    def test_updates_home_and_sidebar_titles_in_order(self):
        changed = apply_story_title_translations(
            self.issue_path, self.catalog_path, 3,
            ["L'Impero colpisce ancora", "Walter Murch"],
        )
        self.assertTrue(changed)
        issue = json.loads(self.issue_path.read_text(encoding="utf-8")[len("window.ISSUE="):-1])
        catalog = json.loads(self.catalog_path.read_text(encoding="utf-8")[len("window.CATALOG="):-1])
        self.assertEqual([x["title_it"] for x in issue["stories"]],
                         ["L'Impero colpisce ancora", "Walter Murch"])
        self.assertEqual(catalog[0]["stories_it"], ["L'Impero colpisce ancora", "Walter Murch"])
        self.assertNotIn("stories_it", catalog[1])

    def test_identical_existing_translations_are_idempotent(self):
        titles = ["L'Impero colpisce ancora", "Walter Murch"]
        apply_story_title_translations(self.issue_path, self.catalog_path, 3, titles)
        self.assertFalse(apply_story_title_translations(self.issue_path, self.catalog_path, 3, titles))

    def test_reviewed_corrections_can_replace_existing_story_and_article_titles(self):
        old_stories=["L'Impero colpisce ancora","Walter Murch"]
        new_stories=["L'Impero colpisce ancora - revisione","Walter Murch"]
        old_articles=["L'Impero colpisce ancora","Creare spiagge con granelli di sabbia"]
        new_articles=["L'Impero colpisce ancora - versione rivista",old_articles[1]]
        apply_story_title_translations(self.issue_path,self.catalog_path,3,old_stories)
        apply_article_title_translations(self.reading_path,3,old_articles)
        apply_story_title_translations(self.issue_path,self.catalog_path,3,new_stories,allow_existing_overwrite=True)
        apply_article_title_translations(self.reading_path,3,new_articles,allow_existing_overwrite=True)
        issue=json.loads(self.issue_path.read_text(encoding="utf-8")[len("window.ISSUE="):-1])
        catalog=json.loads(self.catalog_path.read_text(encoding="utf-8")[len("window.CATALOG="):-1])
        reading=json.loads(self.reading_path.read_text(encoding="utf-8")[len("window.CINEFEX_READING="):-1])
        self.assertEqual([x["title_it"] for x in issue["stories"]],new_stories)
        self.assertEqual(catalog[0]["stories_it"],new_stories)
        self.assertEqual([x["title_it"] for x in reading["articles"]],new_articles)

    def test_refuses_to_overwrite_existing_translations(self):
        apply_story_title_translations(
            self.issue_path, self.catalog_path, 3,
            ["L'Impero colpisce ancora", "Walter Murch"],
        )
        before_issue = self.issue_path.read_text(encoding="utf-8")
        before_catalog = self.catalog_path.read_text(encoding="utf-8")
        with self.assertRaises(ValueError):
            apply_story_title_translations(
                self.issue_path, self.catalog_path, 3,
                ["Un titolo diverso", "Walter Murch"],
            )
        self.assertEqual(self.issue_path.read_text(encoding="utf-8"), before_issue)
        self.assertEqual(self.catalog_path.read_text(encoding="utf-8"), before_catalog)

    def test_rejects_mismatched_home_and_sidebar_source_titles(self):
        raw = self.catalog_path.read_text(encoding="utf-8").replace("Walter Murch", "Different title")
        self.catalog_path.write_text(raw, encoding="utf-8")
        with self.assertRaises(ValueError):
            apply_story_title_translations(
                self.issue_path, self.catalog_path, 3,
                ["L'Impero colpisce ancora", "Walter Murch"],
            )


if __name__ == "__main__":
    unittest.main()


class ReaderLocalizationScriptTests(unittest.TestCase):
    def test_inserts_scripts_in_required_order_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "index.html"
            path.write_text('<script src="data.js?v=1"></script><script src="../../assets/js/reader.js?v=1"></script>', encoding="utf-8")
            self.assertTrue(apply_reader_localization_scripts(path))
            content = path.read_text(encoding="utf-8")
            self.assertLess(content.index("issue-localization.js"), content.index("reader.js"))
            self.assertLess(content.index("reader.js"), content.index("assets/js/i18n.js"))
            self.assertFalse(apply_reader_localization_scripts(path))

    def test_repairs_misordered_and_duplicate_localization_tags(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "index.html"
            path.write_text(
                '<script src="data.js"></script>'
                '<script src="../../assets/js/i18n.js?v=old"></script>'
                '<script src="../../assets/js/reader.js"></script>'
                '<script src="../../assets/js/issue-localization.js?v=old"></script>'
                '<script src="../../assets/js/i18n.js?v=duplicate"></script>',
                encoding="utf-8",
            )
            self.assertTrue(apply_reader_localization_scripts(path))
            content = path.read_text(encoding="utf-8")
            self.assertLess(content.index("data.js"), content.index("issue-localization.js"))
            self.assertLess(content.index("issue-localization.js"), content.index("reader.js"))
            self.assertLess(content.index("reader.js"), content.index("assets/js/i18n.js"))
            self.assertEqual(content.count("issue-localization.js"), 1)
            self.assertEqual(content.count("assets/js/i18n.js"), 1)
            self.assertFalse(apply_reader_localization_scripts(path))

    def test_rejects_missing_reader_bootstrap(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "index.html"
            path.write_text('<script src="data.js"></script>', encoding="utf-8")
            with self.assertRaises(ValueError):
                apply_reader_localization_scripts(path)
