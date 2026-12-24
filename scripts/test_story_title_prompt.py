import unittest
from translation_prompt import build_story_titles_prompt, parse_story_titles_response


class StoryTitlePromptTests(unittest.TestCase):
    def setUp(self):
        self.stories = [{"title": "The Empire Strikes Back"}, {"title": "Walter Murch"},
                        {"title": "Star Wars"}]

    def test_builds_prompt_in_source_order(self):
        prompt = build_story_titles_prompt(3, self.stories)
        self.assertIn("The Empire Strikes Back", prompt)
        self.assertIn('"index":2', prompt)

    def test_parses_exact_ordered_titles(self):
        result = parse_story_titles_response(
            '{"titles":["L\'impero colpisce ancora","Walter Murch","Star Wars"]}',
            self.stories,
        )
        self.assertEqual(result[2], "Star Wars")

    def test_rejects_changed_star_wars(self):
        with self.assertRaisesRegex(ValueError, "Star Wars"):
            parse_story_titles_response('{"titles":["A","B","Guerre stellari"]}', self.stories)

    def test_rejects_long_dash(self):
        with self.assertRaisesRegex(ValueError, "Long dash"):
            parse_story_titles_response('{"titles":["A – B","B","Star Wars"]}', self.stories)


if __name__ == "__main__":
    unittest.main()
