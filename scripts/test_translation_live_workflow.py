import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/translation-agent.yml"


class LiveWorkflowSafetyTests(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def test_external_main_pushes_are_gated_and_other_automatic_triggers_are_absent(self):
        self.assertIn("workflow_dispatch:", self.text)
        self.assertIn("schedule:", self.text)
        self.assertNotIn("pull_request:", self.text)
        self.assertIn("push:", self.text)
        self.assertIn("branches: [main]", self.text)
        self.assertIn("github.event_name == 'push'", self.text)
        self.assertIn("vars.CINEFEX_TRANSLATION_LIVE_ENABLED == 'true'", self.text)
        self.assertIn("vars.COPILOT_ZERO_COST_CONFIRMED == 'true'", self.text)
        self.assertIn("vars.COPILOT_PRIVACY_OPT_OUT_CONFIRMED == 'true'", self.text)

    def test_manual_confirmations_default_to_false(self):
        self.assertIn("confirm_zero_cost:", self.text)
        self.assertIn("confirm_privacy_opt_out:", self.text)
        self.assertGreaterEqual(self.text.count("default: false"), 2)
        self.assertIn("I_CONFIRM_ZERO_COST_ONLY", self.text)
        self.assertIn("I_CONFIRM_TRAINING_OPT_OUT", self.text)

    def test_single_issue_execution_is_serial_and_fail_closed(self):
        self.assertIn("group: cinefex-translation-agent-main", self.text)
        self.assertIn("cancel-in-progress: false", self.text)
        self.assertIn("timeout-minutes: 60", self.text)
        self.assertIn("python scripts/translation_agent.py --dry-run", self.text)
        self.assertIn("python -m unittest discover -s scripts -p 'test_*.py'", self.text)
        self.assertIn("python scripts/verify-reader-view.py", self.text)
        self.assertIn("python scripts/translation_pipeline.py --dry-run", self.text)
        self.assertIn("python scripts/translation_executor.py --execute", self.text)
        self.assertIn('git add "content/it/issues/$ISSUE/pages"', self.text)
        self.assertNotIn("git add -A", self.text)
        self.assertIn("id: translate", self.text)
        self.assertIn("python scripts/sync_translation_status.py --write", self.text)
        self.assertIn("python scripts/sync_translation_status.py --check", self.text)
        self.assertIn("python scripts/translation_changelog.py --report", self.text)
        self.assertIn("git fetch origin main", self.text)
        self.assertIn("git rebase origin/main", self.text)
        self.assertIn("git push origin HEAD:refs/heads/main", self.text)
        self.assertIn("agent-recovery/translation-", self.text)
        self.assertIn("git commit --amend --no-edit", self.text)
        self.assertNotIn("git push --force", self.text)
        self.assertNotIn("git push -f", self.text)

    def test_minimum_permissions_and_copilot_request_scope(self):
        self.assertIn("contents: write", self.text)
        self.assertIn("copilot-requests: write", self.text)
        self.assertIn("GITHUB_TOKEN:", self.text)
        self.assertIn("npm install --global @github/copilot", self.text)


if __name__ == "__main__":
    unittest.main()
