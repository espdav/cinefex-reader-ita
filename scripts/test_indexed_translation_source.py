import json
import tempfile
import unittest
import zlib
from pathlib import Path

from indexed_translation_source import extract_issue_indexed_sources


class IndexedTranslationSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "scripts/reader-view").mkdir(parents=True)
        (self.root / "issues/11").mkdir(parents=True)
        (self.root / "assets/data/search/text").mkdir(parents=True)
        (self.root / "scripts/reader-view/common.py").write_text(
            "import json, zlib\n"
            "def read_assignment(path): return json.loads(path.read_text().split('=',1)[1].strip().removesuffix(';'))\n"
            "def read_index(root, issue):\n"
            " body=(root/f'assets/data/search/text/{issue}.js').read_text()\n"
            " value=json.loads(body[body.index(',')+1:body.rfind(')')])\n"
            " return {row[0]:row[2] for row in value['pages']}\n"
            "def part_text(part,pages):\n"
            " value=list(pages[part['index']])\n"
            " for start,end,replacement in reversed(part.get('patches',[])): value[start:end]=list(replacement)\n"
            " return ''.join(value[part['start']:part['end']])\n"
            "def validate(config,root):\n"
            " pages=read_index(root,config['issue'])\n"
            " for article in config['articles']:\n"
            "  for part in [p for b in article['blocks'] for p in b.get('parts',[])]:\n"
            "   assert part['index'] in pages and 0<=part['start']<=part['end']<=len(pages[part['index']])\n"
            " return len(config['articles'])\n",
            encoding="utf-8",
        )
        self.source_text = "Alpha paragraph. Beta caption. Heading."
        crc = zlib.crc32(self.source_text.encode("utf-8"))
        config = {
            "issue": 11,
            "articles": [{
                "id": "1", "format": "indexed", "title": "Article", "author": "Writer",
                "refs": ["5"],
                "indexCrc": {"5": crc},
                "blocks": [
                    {"type": "p", "ref": "5", "parts": [{"index": "5", "start": 0, "end": 17}]},
                    {"type": "figure", "ref": "5", "parts": [{"index": "5", "start": 18, "end": 31}]},
                    {"type": "h2", "ref": "5", "parts": [{"index": "5", "start": 32, "end": 40}]},
                ],
            }],
        }
        (self.root / "issues/11/reading.js").write_text("window.CINEFEX_READING=" + json.dumps(config) + ";", encoding="utf-8")
        index = {"pages": [["5", "Article", self.source_text]]}
        (self.root / "assets/data/search/text/11.js").write_text(
            'CinefexSearchData.register("text/11",' + json.dumps(index) + ");", encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_extracts_paragraphs_headings_and_caption_in_reader_order(self):
        result = extract_issue_indexed_sources(self.root, 11)
        article = result[0]
        self.assertEqual(article["source_file"], "assets/data/search/text/11.js")
        self.assertEqual(article["pages"][0]["paragraphs"], ["Alpha paragraph.", "Heading."])
        self.assertEqual(article["pages"][0]["paragraph_types"], ["p", "h2"])
        self.assertEqual(article["pages"][0]["captions"], ["Beta caption."])

    def test_rejects_non_indexed_issue(self):
        with self.assertRaisesRegex(ValueError, "restricted"):
            extract_issue_indexed_sources(self.root, 10)


if __name__ == "__main__":
    unittest.main()
