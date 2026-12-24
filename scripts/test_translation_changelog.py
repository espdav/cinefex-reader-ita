import json,tempfile,unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
import subprocess
from translation_changelog import INTRO,prepend_entry,synchronized_now

class ChangelogTests(unittest.TestCase):
 def test_prepend_preserves_intro_and_orders_newest_first(self):
  old=INTRO+"\n\n- **24 dicembre 2026 alle ore 19:33 CET:** Evento precedente.\n"
  report={"candidate_issue":3,"new_page_count":9,"updated_page_count":3,"footer_repair_count":0,"legacy_footer_migration_count":2,"story_count":3,"writes_performed":True}
  when=datetime(2026,12,24,20,0,tzinfo=__import__("zoneinfo").ZoneInfo("Europe/Rome"))
  result=prepend_entry(old,report,when)
  self.assertTrue(result.startswith(INTRO+"\n\n- **24 dicembre 2026 alle ore 20:00 CET:**"))
  self.assertIn("translation_complete: true",result)
  self.assertIn("3 record preesistenti integrati (0 footer ripristinati; 2 footer legacy separati)",result)
  self.assertIn("Evento precedente",result)
 def test_refuses_uncommitted_or_out_of_order_event(self):
  when=datetime(2026,12,24,19,0,tzinfo=__import__("zoneinfo").ZoneInfo("Europe/Rome"))
  with self.assertRaises(ValueError): prepend_entry(INTRO,{"candidate_issue":3,"writes_performed":False},when)
  old=INTRO+"\n\n- **24 dicembre 2026 alle ore 19:33 CET:** Evento.\n"
  with self.assertRaisesRegex(ValueError,"not newer"): prepend_entry(old,{"candidate_issue":3,"writes_performed":True},when)
 def test_clock_must_be_synchronized(self):
  result=type("Result",(),{"stdout":"no"})()
  with patch("translation_changelog.subprocess.run",return_value=result):
   with self.assertRaisesRegex(RuntimeError,"not NTP-synchronized"): synchronized_now()
 def test_records_original_and_italian_title_pairs(self):
  report={"candidate_issue":3,"new_page_count":7,"story_count":1,"article_title_new_count":1,
          "related_new_count":1,"writes_performed":True,
          "title_translations":[{"type":"articolo","original":"The Fly","italiano":"La mosca"}]}
  result=prepend_entry(INTRO+"\\n\\n- **24 dicembre 2026 alle ore 19:00 CET:** previous.",report,
    datetime(2026,12,24,20,0,tzinfo=__import__("zoneinfo").ZoneInfo("Europe/Rome")))
  self.assertIn("The Fly → La mosca",result)
if __name__=="__main__": unittest.main()
