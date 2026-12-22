import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_corpus import build_corpus, normalize_tokens


class CorpusBuilderTests(unittest.TestCase):
    def make_repo(self, root: Path):
        (root / "assets/data/search/text").mkdir(parents=True)
        (root / "assets/data").mkdir(exist_ok=True)
        (root / "issues/1").mkdir(parents=True)
        catalog = [{"issue": 1, "date": "March 1980"}]
        (root / "assets/data/catalog.js").write_text(
            "window.CATALOG=" + json.dumps(catalog) + ";", encoding="utf-8"
        )
        text_data = {
            "issue": 1,
            "date": "March 1980",
            "pages": [
                ["1", "Cover", "cover text must not be indexed"],
                ["4", "Star Trek", "Douglas Trumbull created miniature effects for Star Trek."],
                ["5", "Star Trek", "The motion control camera photographed the model."],
                ["6", "Alien", "H R Giger designed the alien creature."],
            ],
        }
        (root / "assets/data/search/text/1.js").write_text(
            'CinefexSearchData.register("text/1",'
            + json.dumps(text_data)
            + ");",
            encoding="utf-8",
        )
        reading = {
            "issue": 1,
            "articles": [
                {
                    "id": "1",
                    "title": "Star Trek: The Motion Picture",
                    "author": "Don Shay",
                    "indices": [1, 2],
                    "refs": ["4", "5"],
                },
                {
                    "id": "2",
                    "title": "Alien",
                    "author": "Don Shay",
                    "indices": [3],
                    "refs": ["6"],
                },
            ],
        }
        (root / "issues/1/reading.js").write_text(
            "window.CINEFEX_READING=" + json.dumps(reading) + ";",
            encoding="utf-8",
        )

    def test_builds_article_mapped_pages_and_search_shards(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            output = Path(temp) / "out"
            self.make_repo(root)
            meta = build_corpus(root, output, strict=True)

            self.assertEqual(meta["issueCount"], 1)
            self.assertEqual(meta["pageCount"], 3)
            issue = json.loads((output / "issues/1.json").read_text(encoding="utf-8"))
            self.assertEqual([p["articleId"] for p in issue["pages"]], ["1", "1", "2"])
            self.assertEqual(issue["pages"][0]["readerUrl"],
                             "https://espdav.github.io/cinefex-reader-ita/issues/1/index.html?reading=text#page=4")
            do_shard = json.loads((output / "words/do.json").read_text(encoding="utf-8"))
            de_shard = json.loads((output / "words/de.json").read_text(encoding="utf-8"))
            self.assertIn(1001, do_shard["douglas"])
            self.assertIn(1003, de_shard["designed"])

    def test_english_tokenization(self):
        self.assertEqual(
            normalize_tokens("The miniature's motion-control camera, 1980!"),
            ["miniature", "motion", "control", "camera", "1980"],
        )

    def test_strict_mode_rejects_missing_reading_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            output = Path(temp) / "out"
            self.make_repo(root)
            (root / "issues/1/reading.js").unlink()
            with self.assertRaises(ValueError):
                build_corpus(root, output, strict=True)


if __name__ == "__main__":
    unittest.main()
