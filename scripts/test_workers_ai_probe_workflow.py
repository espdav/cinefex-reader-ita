import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/workers-ai-probe.yml"


class WorkersAIProbeWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def test_manual_confirmation_and_persistent_gates_are_required(self):
        self.assertIn("workflow_dispatch:", self.text)
        self.assertIn("confirm_zero_cost:", self.text)
        self.assertIn("confirm_workers_ai_privacy:", self.text)
        self.assertEqual(self.text.count("default: false"), 2)
        self.assertIn("vars.WORKERS_AI_ZERO_COST_CONFIRMED == 'true'", self.text)
        self.assertIn("vars.WORKERS_AI_PRIVACY_CONFIRMED == 'true'", self.text)
        self.assertIn("vars.CLOUDFLARE_ACCOUNT_ID != ''", self.text)

    def test_probe_has_read_only_permissions_and_never_runs_translation(self):
        self.assertIn("permissions:\n  contents: read", self.text)
        self.assertNotIn("contents: write", self.text)
        self.assertIn("CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}", self.text)
        self.assertIn("CLOUDFLARE_ACCOUNT_ID: ${{ vars.CLOUDFLARE_ACCOUNT_ID }}", self.text)
        self.assertIn("python scripts/workers_ai_translation.py --probe", self.text)
        self.assertNotIn("translation_executor.py", self.text)
        self.assertNotIn("git push", self.text)
        self.assertNotIn("content/it/issues", self.text)


if __name__ == "__main__":
    unittest.main()
