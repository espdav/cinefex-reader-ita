import json,tempfile,unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
import subprocess
from translation_changelog import INTRO,prepend_entry,synchronized_now,transition_completed_translation_rd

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
 def test_accepts_the_seconds_and_the_real_changelog(self):
  # Entries written by hand carry the seconds: a finished issue must not be blocked by them.
  zone=__import__("zoneinfo").ZoneInfo("Europe/Rome"); report={"candidate_issue":4,"writes_performed":True}
  old=INTRO+"\n\n- **26 dicembre 2026 alle ore 19:50:09 CET:** previous."
  self.assertIn("issue 4",prepend_entry(old,report,datetime(2026,12,26,19,50,10,tzinfo=zone)))
  with self.assertRaises(ValueError): prepend_entry(old,report,datetime(2026,12,26,19,50,9,tzinfo=zone))
  real=(Path(__file__).resolve().parents[1]/"CHANGELOG.md").read_text(encoding="utf-8")
  self.assertTrue(prepend_entry(real,report,datetime(2099,1,1,tzinfo=zone)).endswith(real[len(INTRO):].lstrip("\n")))
 def test_clock_must_be_synchronized(self):
  result=type("Result",(),{"stdout":"no"})()
  with patch("translation_changelog.subprocess.run",return_value=result):
   with self.assertRaisesRegex(RuntimeError,"not NTP-synchronized"): synchronized_now()
 def test_records_original_and_italian_title_pairs(self):
  report={"candidate_issue":3,"new_page_count":7,"story_count":1,"article_title_new_count":1,
          "related_new_count":1,"writes_performed":True,
          "title_translations":[{"type":"articolo","original":"The Fly","italiano":"La mosca"}]}
  result=prepend_entry(INTRO+"\n\n- **24 dicembre 2026 alle ore 19:00 CET:** previous.",report,
    datetime(2026,12,24,20,0,tzinfo=__import__("zoneinfo").ZoneInfo("Europe/Rome")))
  self.assertIn("The Fly → La mosca",result)
if __name__=="__main__": unittest.main()


def roadmap_fixture():
 return """# ROADMAP
## Riepilogo
| **ADESSO** | | | |
| RD-14 | Agent | IN CORSO | MAX |
| **PROSSIMO** | | | |
| RD-05 | Issues 4–10 | IN CORSO | MEDIA |
| RD-07 | Issues 11–172 | DA FARE | MEDIA |
| **PIÙ AVANTI** | | | |
| RD-12 | MCP | DA FARE | HIGH |
## ADESSO
### RD-14 · Agent

**Stato:** IN CORSO

## PROSSIMO
### RD-05 · Issues 4–10

**Stato:** IN CORSO

### RD-07 · Issues 11–172

**Stato:** DA FARE

### RD-12 · MCP

**Stato:** DA FARE

## Registro permanente dei codici RD

| Codice | Stato |
|---|---|
| RD-03 | RITIRATO |
| RD-05 | ATTIVO |
| RD-07 | ATTIVO |
| RD-12 | ATTIVO |
"""


class RoadmapMilestoneTests(unittest.TestCase):
 def test_rd05_closes_only_when_all_its_issues_are_complete_and_rd07_starts(self):
  manifest={"issues":{str(n):{"translation_complete":True} for n in range(4,11)}}
  roadmap,closed=transition_completed_translation_rd(roadmap_fixture(),manifest)
  self.assertEqual(closed,["RD-05"])
  self.assertNotIn("### RD-05 ·",roadmap)
  self.assertIn("| RD-05 | RITIRATO |",roadmap)
  self.assertIn("### RD-07 · Issues 11–172\n\n**Stato:** IN CORSO",roadmap)
  self.assertIn("| RD-07 | Issues 11–172 | IN CORSO |",roadmap)
  self.assertLess(roadmap.index("### RD-07 ·"),roadmap.index("## PROSSIMO"))
 def test_rd05_does_not_close_with_one_incomplete_issue(self):
  issues={str(n):{"translation_complete":True} for n in range(4,11)}
  issues["10"]["translation_complete"]=False
  roadmap,closed=transition_completed_translation_rd(roadmap_fixture(),{"issues":issues})
  self.assertEqual(closed,[])
  self.assertIn("### RD-05 ·",roadmap)
 def test_rd07_closes_after_all_issues_11_to_172(self):
  roadmap,closed=transition_completed_translation_rd(roadmap_fixture(),{"issues":{str(n):{"translation_complete":True} for n in range(4,11)}})
  self.assertEqual(closed,["RD-05"])
  manifest={"issues":{str(n):{"translation_complete":True} for n in range(11,173)}}
  updated,closed=transition_completed_translation_rd(roadmap,manifest)
  self.assertEqual(closed,["RD-07"])
  self.assertNotIn("### RD-07 ·",updated)
  self.assertIn("| RD-07 | RITIRATO |",updated)
