import json
import unittest

from translation_prompt import build_translation_prompt, parse_translation_response


class TranslationPromptTests(unittest.TestCase):
    def setUp(self):
        self.source = [
            {"page": "4", "source_heading": "TITLE", "paragraphs": ["First.", "Second."], "captions": ["Caption."]},
            {"page": "5", "source_heading": "", "paragraphs": ["Third."], "captions": []},
        ]
        self.output = {
            "pages": [
                {"page": "4", "heading": "TITOLO", "paragraphs": ["Primo.", "Secondo."], "captions": ["Didascalia."]},
                {"page": "5", "heading": "", "paragraphs": ["Terzo."], "captions": []},
            ]
        }

    def test_prompt_requires_exact_structural_coverage_and_keeps_captions_separate(self):
        prompt = build_translation_prompt(3, {"id": "1", "title": "Article", "author": "Author"}, self.source)
        self.assertIn("Star Wars deve restare sempre Star Wars", prompt)
        self.assertIn('"captions"', prompt)
        self.assertIn('"paragraphs"', prompt)
        self.assertIn("Non unire né dividere elementi", prompt)

    def test_validates_structural_translation_payload(self):
        result = parse_translation_response(json.dumps(self.output, ensure_ascii=False), self.source)
        self.assertEqual(result[0]["captions"], ["Didascalia."])
        self.assertEqual(result[1]["heading"], "")

    def test_accepts_single_json_code_fence_but_no_extra_prose(self):
        fenced = "```json\n" + json.dumps(self.output, ensure_ascii=False) + "\n```"
        self.assertEqual(len(parse_translation_response(fenced, self.source)), 2)
        with self.assertRaisesRegex(ValueError, "strict JSON"):
            parse_translation_response("Ecco la traduzione:\n" + json.dumps(self.output), self.source)

    def test_rejects_missing_paragraphs_captions_and_reordered_pages(self):
        broken = json.loads(json.dumps(self.output))
        broken["pages"][0]["paragraphs"].pop()
        with self.assertRaisesRegex(ValueError, "paragraph count"):
            parse_translation_response(json.dumps(broken), self.source)
        broken = json.loads(json.dumps(self.output))
        broken["pages"][0]["captions"] = []
        with self.assertRaisesRegex(ValueError, "caption count"):
            parse_translation_response(json.dumps(broken), self.source)
        broken = json.loads(json.dumps(self.output))
        broken["pages"].reverse()
        with self.assertRaisesRegex(ValueError, "page order"):
            parse_translation_response(json.dumps(broken), self.source)


if __name__ == "__main__":
    unittest.main()
