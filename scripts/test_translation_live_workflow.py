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
        self.assertIn("vars.WORKERS_AI_ZERO_COST_CONFIRMED == 'true'", self.text)
        self.assertIn("vars.WORKERS_AI_PRIVACY_CONFIRMED == 'true'", self.text)
        self.assertIn("vars.CLOUDFLARE_ACCOUNT_ID != ''", self.text)
        self.assertIn("inputs.mode == 'probe'", self.text)
        self.assertIn("vars.CINEFEX_TRANSLATION_LIVE_ENABLED == 'true'", self.text)

    def test_manual_confirmations_default_to_false(self):
        self.assertIn("confirm_zero_cost:", self.text)
        self.assertIn("confirm_workers_ai_privacy:", self.text)
        self.assertIn("mode:", self.text)
        self.assertIn("options: [probe, translate]", self.text)
        self.assertIn("default: probe", self.text)
        self.assertGreaterEqual(self.text.count("default: false"), 2)
        self.assertIn("I_CONFIRM_WORKERS_FREE_ONLY", self.text)
        self.assertIn("I_CONFIRM_WORKERS_AI_PRIVACY", self.text)

    def test_single_issue_execution_is_serial_and_fail_closed(self):
        self.assertIn("group: cinefex-translation-agent-main", self.text)
        self.assertIn("cancel-in-progress: false", self.text)
        self.assertIn("timeout-minutes: 60", self.text)
        self.assertIn("python scripts/translation_agent.py --dry-run", self.text)
        self.assertIn("python -m unittest discover -s scripts -p 'test_*.py'", self.text)
        self.assertIn("python scripts/verify-reader-view.py", self.text)
        self.assertIn("python scripts/translation_pipeline.py --dry-run", self.text)
        self.assertIn("python scripts/translation_executor.py --execute", self.text)
        self.assertIn("python scripts/workers_ai_translation.py --probe", self.text)
        self.assertIn("if: env.CINEFEX_AGENT_MODE == 'probe'", self.text)
        self.assertIn("if: env.CINEFEX_AGENT_MODE == 'translate'", self.text)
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

    def test_minimum_permissions_and_workers_ai_secret_scope(self):
        self.assertIn("contents: write", self.text)
        self.assertNotIn("copilot-requests: write", self.text)
        self.assertNotIn("GITHUB_TOKEN:", self.text)
        self.assertNotIn("npm install --global @github/copilot", self.text)
        self.assertIn("CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}", self.text)
        self.assertIn("CLOUDFLARE_ACCOUNT_ID: ${{ vars.CLOUDFLARE_ACCOUNT_ID }}", self.text)
        self.assertIn("CINEFEX_AGENT_MODE:", self.text)

if __name__ == "__main__":
    unittest.main()
