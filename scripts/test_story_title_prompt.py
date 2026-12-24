import json,unittest
from translation_prompt import build_story_titles_prompt,parse_story_titles_response,build_article_titles_prompt,parse_article_titles_response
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
 def test_article_title_prompt_and_parser(self):
  titles=["Turn on Your Heartlight: Inside E.T.","The Empire Strikes Back","Star Wars"]
  self.assertIn("source_article_titles",build_article_titles_prompt(11,titles))
  self.assertEqual(parse_article_titles_response(json.dumps({"titles":["Accendi il tuo cuore: dentro E.T.","L'Impero colpisce ancora","Star Wars"]}),titles),
                   ["Accendi il tuo cuore: dentro E.T.","L'Impero colpisce ancora","Star Wars"])
  with self.assertRaisesRegex(ValueError,"Star Wars"):
   parse_article_titles_response('{"titles":["Titolo","Titolo","Guerre stellari"]}',titles)
  with self.assertRaisesRegex(ValueError,"Long dash"):
   parse_article_titles_response('{"titles":["Titolo – altro","Titolo","Star Wars"]}',titles)
if __name__=="__main__": unittest.main()
