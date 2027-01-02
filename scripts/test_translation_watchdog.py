import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from translation_watchdog import decide,stalled
NOW=datetime(2026,12,26,16,0,tzinfo=timezone.utc)
def run(minutes,status="completed"): return {"created_at":(NOW-timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ"),"status":status}
class WatchdogTests(unittest.TestCase):
 def test_starts_only_after_two_hours_of_silence(self):
  for minutes,expected in ((5,False),(75,False),(119,False),(120,True),(600,True)): self.assertEqual(decide([run(minutes),run(900)],NOW)[0],expected,minutes)
  self.assertTrue(decide([],NOW)[0])
 def test_never_adds_a_run_to_one_active_or_waiting(self):
  for status in ("in_progress","queued","waiting","pending","requested"): self.assertFalse(decide([run(300,status),run(400)],NOW)[0],status)
 def test_workflow_never_calls_the_model_and_only_dispatches_the_agent(self):
  text=(Path(__file__).resolve().parents[1]/".github/workflows/translation-agent-reserve.yml").read_text(encoding="utf-8")
  self.assertNotIn("GEMINI",text); self.assertNotIn("contents: write",text); self.assertIn("steps.check.outputs.start == 'true'",text)
  self.assertEqual(text.count("/dispatches"),1); self.assertIn("translation-agent.yml",text); self.assertNotIn("group: cinefex-translation-agent-main",text)
 def test_reports_only_runs_stopped_three_times_at_the_same_point_without_publishing(self):
  job=lambda step=None,published=False: [{"name":"translate","steps":[{"name":"Checkout","conclusion":"success"},*([{"name":step,"conclusion":"failure"}] if step else []),{"name":"Refresh the site after a publication","conclusion":"success" if published else "skipped"}]},{"name":"alert","steps":[]}]
  self.assertEqual(stalled([job("A"),job("A"),job("A"),job()]),"A")
  for runs in ([job("A"),job("A")],[job("A"),job("B"),job("A")],[job("A",True),job("A"),job("A")],[job("A"),job(),job("A")],[job(),job("A"),job("A"),job("A")]): self.assertIsNone(stalled(runs))
if __name__=="__main__": unittest.main()
