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
 def test_an_entry_never_blocks_and_takes_its_place_in_time(self):
  zone=__import__("zoneinfo").ZoneInfo("Europe/Rome"); report={"candidate_issue":4,"writes_performed":True}; at=lambda s: datetime(2026,12,26,19,50,s,tzinfo=zone)
  old=INTRO+"\n\n- **26 dicembre 2026 alle ore 19:50:09 CET:** nuova.\n\n- **26 dicembre 2026 alle ore 19:40 CET:** vecchia.\n\n## Cronologia precedente\n\n- **testo**\n"
  order=lambda text: [text.index(x) for x in ("issue 4","nuova.","vecchia.","## Cronologia")]
  a,n,v,c=order(prepend_entry(old,report,at(10))); self.assertTrue(a<n<v<c)
  a,n,v,c=order(prepend_entry(old,report,at(5))); self.assertTrue(n<a<v<c)
  a,n,v,c=order(prepend_entry(old,report,datetime(2026,12,26,1,0,tzinfo=zone))); self.assertTrue(n<v<a<c)
  for first in ("- **26 dicembre 2026:** senza ora.","- **32 brumaio alle nove** strana.","Testo libero."):
   result=prepend_entry(INTRO+"\n\n"+first+"\n",report,at(10)); self.assertLess(result.index("issue 4"),result.index(first))
 def test_document_problems_are_warnings_and_the_roadmap_still_advances(self):
  import io,sys,translation_changelog as module; from contextlib import redirect_stdout
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory); (root/"content/it").mkdir(parents=True); (root/"CHANGELOG.md").write_text("altro",encoding="utf-8"); (root/"ROADMAP.md").write_text(roadmap_fixture(),encoding="utf-8")
   (root/"content/it/manifest.json").write_text(json.dumps({"issues":{str(n):{"translation_complete":True} for n in range(4,11)}}),encoding="utf-8")
   report=root/"report.json"; report.write_text(json.dumps({"candidate_issue":10,"writes_performed":True}),encoding="utf-8"); out=io.StringIO()
   with patch.object(sys,"argv",["x","--report",str(report),"--changelog",str(root/"CHANGELOG.md")]),patch("translation_changelog.synchronized_now",side_effect=RuntimeError("clock")),redirect_stdout(out): self.assertEqual(module.main(),0)
   self.assertIn("::warning::CHANGELOG entry not written",out.getvalue()); self.assertEqual((root/"CHANGELOG.md").read_text(encoding="utf-8"),"altro"); self.assertIn("| RD-05 | RITIRATO |",(root/"ROADMAP.md").read_text(encoding="utf-8"))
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
