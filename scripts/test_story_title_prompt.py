import json,unittest
from translation_prompt import build_story_titles_prompt,parse_story_titles_response
class StoryTitlePromptTests(unittest.TestCase):
 def test_prompt_and_valid_response(self):
  stories=["Star Wars","The Empire Strikes Back","Walter Murch"]
  prompt=build_story_titles_prompt(3,stories)
  self.assertIn("Star Wars deve restare",prompt)
  self.assertEqual(parse_story_titles_response(json.dumps({"titles":["Star Wars","L'Impero colpisce ancora","Walter Murch"]}),stories),
                   ["Star Wars","L'Impero colpisce ancora","Walter Murch"])
 def test_rejects_count_star_wars_and_long_dash(self):
  with self.assertRaises(ValueError): parse_story_titles_response('{"titles":["Star Wars"]}',["Star Wars","Alien"])
  with self.assertRaisesRegex(ValueError,"Star Wars"): parse_story_titles_response('{"titles":["Guerre stellari"]}',["Star Wars"])
  with self.assertRaisesRegex(ValueError,"Long dash"): parse_story_titles_response('{"titles":["Star Wars","Titolo – altro"]}',["Star Wars","Original"])
if __name__=="__main__": unittest.main()
