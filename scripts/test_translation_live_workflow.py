import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORKFLOW=ROOT/".github/workflows/translation-agent.yml"
CLIENT=ROOT/"scripts/gemini_translation.py"
class LiveWorkflowSafetyTests(unittest.TestCase):
 def setUp(self):
  self.text=WORKFLOW.read_text(encoding="utf-8")
  self.client=CLIENT.read_text(encoding="utf-8")
 def test_main_push_and_dispatch_are_gated(self):
  for value in ("workflow_dispatch:","push:","branches: [main]","vars.CINEFEX_TRANSLATION_LIVE_ENABLED == 'true'"): self.assertIn(value,self.text)
  self.assertNotIn("pull_request:",self.text)
  self.assertNotIn("schedule:",self.text); self.assertNotIn("cron:",self.text)
  self.assertIn("Honor persisted Gemini 429 cooldown",self.text)
  self.assertIn("steps.cooldown.outputs.ready == 'true'",self.text)
  self.assertIn("Validate the next roadmap phase after milestone synchronization",self.text)
  self.assertLess(self.text.index("Update ROADMAP milestones and CHANGELOG"),self.text.index("Validate the next roadmap phase"))
  for path in ("AGENTS.md","CHANGELOG.md","ROADMAP.md","README.md","scripts/test_translation_self_review.py","scripts/test_translation_executor.py","scripts/test_translation_pipeline.py","scripts/test_translation_live_workflow.py","scripts/gemini_translation.py","scripts/translation_cooldown.py","scripts/translation_agent.py","scripts/translation_changelog.py",".github/workflows/translation-agent-dry-run.yml"): self.assertIn(path,self.text)
  self.assertIn(".github/workflows/translation-agent.yml",self.text)
  self.assertIn(".github/workflows/translation-agent-dry-run.yml",self.text)
  self.assertNotIn("scripts/translation_self_review.py",self.text)
  self.assertIn("vars.GEMINI_ZERO_COST_CONFIRMED == 'true'",self.text)
  self.assertIn("vars.GEMINI_PRIVACY_CONFIRMED == 'true'",self.text)
  self.assertIn("actions/cache/restore@v4",self.text)
  self.assertIn("actions/cache/save@v4",self.text)
  self.assertIn("if: always()",self.text)
  self.assertEqual(self.text.count("github.run_id }}-${{ github.run_attempt }}"),2)
 def test_secret_private_and_missing_key_fail_closed(self):
  self.assertIn("GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}",self.text)
  self.assertIn("GEMINI_API_KEY secret is unavailable",(ROOT/"scripts/translation_executor.py").read_text(encoding="utf-8"))
  self.assertNotIn("CLOUDFLARE_API_TOKEN",self.text)
  self.assertNotIn("COPILOT",self.text)
  self.assertNotIn("translation_summary.py",self.text)
  self.assertNotIn("GITHUB_STEP_SUMMARY",self.text)
 def test_serial_one_issue_and_safe_git_publish(self):
  for value in ("group: cinefex-translation-agent-main","cancel-in-progress: false","timeout-minutes: 360","python scripts/translation_agent.py --dry-run","python scripts/sync_translation_status.py --write","python scripts/translation_executor.py --execute","Translate and iteratively review exactly one issue", 'git add "content/it/issues/$ISSUE/pages"',"git fetch origin main","git rebase origin/main","git push origin HEAD:refs/heads/main","agent-recovery/translation-"): self.assertIn(value,self.text)
  self.assertNotIn("python scripts/gemini_translation.py --probe",self.text)
  self.assertNotIn("git add -A",self.text); self.assertNotIn("git push --force",self.text); self.assertNotIn("git push -f",self.text)
 def test_reviewed_pages_are_published_when_the_run_stops_and_the_site_is_refreshed(self):
  step=self.text[self.text.index("Publish the pages already reviewed"):self.text.index("Remove completed issue checkpoints")]
  for value in ("steps.translate.outcome == 'failure'","translation_executor.py --publish-reviewed","sync_translation_status.py --check","git push origin HEAD:refs/heads/main","actions/workflows/pages.yml/dispatches"): self.assertIn(value,step)
  self.assertNotIn("GEMINI",step); self.assertIn("actions: write",self.text)
  self.assertLess(self.text.index("Publish the pages already reviewed"),self.text.index("Save resumable checkpoints"))
 def test_nothing_after_the_reviews_keeps_the_pages_from_being_published(self):
  after=self.text[self.text.index("Update ROADMAP milestones"):self.text.index("Commit and publish one atomic")]
  self.assertEqual(after.count("continue-on-error: true"),2)
  self.assertIn("(steps.translate.outputs.has_work == 'true' && steps.commit.outcome != 'success')",self.text)
 def test_the_tests_of_the_code_run_when_it_changes_and_never_stop_the_hourly_work(self):
  self.assertNotIn("unittest",self.text); self.assertNotIn("node --check",self.text)
  checks=(ROOT/".github/workflows/translation-agent-dry-run.yml").read_text(encoding="utf-8")
  for value in ("- 'scripts/**'","python -m unittest discover -s scripts -p 'test_*.py'","python scripts/verify-reader-view.py","node --check assets/js/reading-view.js"): self.assertIn(value,checks)
 def test_the_owner_is_told_when_the_agent_is_stopped(self):
  notice=self.text[self.text.index("  notice:"):]
  for value in ("needs: translate","if: always()","translation_watchdog.py --stalled","state=closed"): self.assertIn(value,notice)
  self.assertNotIn("GEMINI",notice)
 def test_free_tier_pacing_and_cap(self):
  self.assertIn("MAX_REQUESTS_PER_PROCESS = 300",self.client)
  self.assertIn("MIN_REQUEST_INTERVAL_SECONDS = 4.1",self.client)
  self.assertIn("REVIEW_RESPONSE_SCHEMA",self.client)
  executor=(ROOT/"scripts/translation_executor.py").read_text(encoding="utf-8")
  self.assertIn("reviewer=counted_reviewer",executor)
  self.assertIn("response_schema=REVIEW_RESPONSE_SCHEMA",executor)
  self.assertIn("no retry",self.client.lower())
  cooldown=(ROOT/"scripts/translation_cooldown.py").read_text(encoding="utf-8")
  self.assertIn("FALLBACK_SECONDS=3600",cooldown)
  self.assertIn("Pacific-midnight-RPD",cooldown)
  self.assertIn("google.rpc.RetryInfo",cooldown)
if __name__=="__main__": unittest.main()
