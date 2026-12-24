import json
import tempfile
import unittest
import zlib
from pathlib import Path

from translation_source import extract_issue_native_sources, extract_native_article

ROOT = Path(__file__).resolve().parents[1]


class NativeSourceExtractionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "issues/3/assets").mkdir(parents=True)
        self.html = """<?xml version="1.0"?>
<html><body>
<page page-num="4">
  <p>First <em>paragraph</em>.</p>
  <articleTitle>Native Article Title</articleTitle>
  <p>Subtitle<br/>second line</p>
  <div>article by Example Author</div>\n  <div class="footer">A <person>biography</person>.</div>
</page>
<page page-num="5">
  <div class="img-group"><img src="photo.jpg"/>A useful image caption.</div>
  <p>Following paragraph.</p>
  <div class="img-group"><p>Not a figure: no image.</p></div>
</page>
<page page-num="6"><div class="img-group"><img src="visual-only.jpg"/></div></page>
<page page-num="7"><figure><img src="figure.jpg"/><figcaption>Figure caption.</figcaption></figure></page>
<page page-num="8"><customtag>Unsupported subtitle</customtag></page>
<page page-num="9"><h2>Recognized subtitle</h2></page>
</body></html>"""
        data = self.html.encode("utf-8")
        (self.root / "issues/3/assets/1.ReadingView.html").write_bytes(data)
        self.article = {
            "id": "1",
            "format": "native",
            "source": "https://archive.org/example/1.ReadingView.html",
            "sourceBytes": len(data),
            "sourceCrc": zlib.crc32(data) & 0xFFFFFFFF,
            "refs": ["4", "5"],
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_extracts_paragraphs_headings_and_image_captions_in_page_order(self):
        result = extract_native_article(self.root, 3, self.article)
        self.assertEqual(result["source_file"], "issues/3/assets/1.ReadingView.html")
        self.assertEqual([page["page"] for page in result["pages"]], ["4", "5"])
        self.assertEqual(result["pages"][0]["source_heading"], "Native Article Title")
        self.assertEqual(result["pages"][0]["paragraphs"], ["First paragraph.", "Subtitle\nsecond line", "article by Example Author"])
        self.assertEqual(result["pages"][0]["captions"], [])
        self.assertEqual(result["pages"][0]["footers"], ["A biography."])
        self.assertEqual(result["pages"][1]["paragraphs"], ["Following paragraph.", "Not a figure: no image."])
        self.assertEqual(result["pages"][1]["captions"], ["A useful image caption."])

    def test_extracts_semantic_figure_caption(self):
        self.article["refs"] = ["7"]
        result = extract_native_article(self.root, 3, self.article)
        self.assertEqual(result["pages"][0]["captions"], ["Figure caption."])

    def test_extracts_standalone_subtitle(self):
        self.article["refs"] = ["9"]
        result = extract_native_article(self.root, 3, self.article)
        self.assertEqual(result["pages"][0]["paragraphs"], ["Recognized subtitle"])

    def test_rejects_unclassified_visible_text(self):
        self.article["refs"] = ["8"]
        with self.assertRaisesRegex(ValueError, "unsupported visible text"):
            extract_native_article(self.root, 3, self.article)

    def test_skips_image_only_page_without_visible_caption(self):
        self.article["refs"] = ["6"]
        result = extract_native_article(self.root, 3, self.article)
        self.assertEqual(result["pages"], [])

    def test_rejects_source_integrity_mismatch(self):
        self.article["sourceCrc"] ^= 1
        with self.assertRaisesRegex(ValueError, "source integrity mismatch"):
            extract_native_article(self.root, 3, self.article)

    def test_rejects_missing_article_page_reference(self):
        self.article["refs"] = ["4", "99"]
        with self.assertRaisesRegex(ValueError, "source pages missing"):
            extract_native_article(self.root, 3, self.article)

    def test_issue3_all_native_articles_are_extractable_from_verified_local_sources(self):
        articles = extract_issue_native_sources(ROOT, 3)
        self.assertEqual([article["article_id"] for article in articles], ["1", "2", "3"])
        self.assertEqual(sum(len(article["pages"]) for article in articles), 37)
        self.assertTrue(all(page["paragraphs"] or page["captions"] or page["source_heading"]
                            for article in articles for page in article["pages"]))


    def test_native_extractor_covers_direct_and_archived_readingview_samples(self):
        for issue in (1,4,41,126):
            with self.subTest(issue=issue):
                articles=extract_issue_native_sources(ROOT,issue)
                self.assertTrue(articles)
                self.assertTrue(all(article["pages"] for article in articles),f"issue {issue} contains an empty extracted article")

    def test_interactive_issue127_uses_verified_flow_and_search_recipe(self):
        articles=extract_issue_native_sources(ROOT,127)
        self.assertEqual(len(articles),4)
        feature1=next(article for article in articles if article["article_id"]=="feature-1")
        self.assertTrue(any("Jon Favreau" in paragraph for page in feature1["pages"] for paragraph in page["paragraphs"]))
        self.assertTrue(any(page["captions"] for page in feature1["pages"]))
        self.assertTrue(any(page["footers"] for page in feature1["pages"]))
        feature2=next(article for article in articles if article["article_id"]=="feature-2")
        self.assertTrue(any("feedback loop" in paragraph.lower() for page in feature2["pages"] for paragraph in page["paragraphs"]))

    def test_all_interactive_and_mank_issues_extract_from_authorized_sources(self):
        for issue in range(127,173):
            with self.subTest(issue=issue):
                articles=extract_issue_native_sources(ROOT,issue)
                self.assertTrue(articles)
                self.assertTrue(all(article["pages"] for article in articles),f"issue {issue} contains an empty extracted article")

    def test_mank_issue172_preserves_paragraphs_credits_and_gallery_captions(self):
        articles=extract_issue_native_sources(ROOT,172)
        mank=next(article for article in articles if article["article_id"]=="mank")
        text_pages=[page for page in mank["pages"] if page["page"].startswith("15.")]
        self.assertEqual(len(text_pages),27)
        self.assertTrue(text_pages[0]["paragraphs"][0].startswith("First images fade"))
        self.assertTrue(any(page["footers"] for page in text_pages))
        self.assertTrue(any(page["captions"] for page in text_pages))

    def test_rejects_non_native_article(self):
        self.article["format"] = "indexed"
        with self.assertRaisesRegex(ValueError, "native extractor requires"):
            extract_native_article(self.root, 3, self.article)


if __name__ == "__main__":
    unittest.main()
