"""Compatibility check for the base-branch PR audit workflow.

The base workflow still invokes this historical test filename. The Copilot
client itself has been removed; this test asserts that retirement while the
workflow update is reviewed and merged.
"""
from pathlib import Path
import unittest


class RetiredCopilotTests(unittest.TestCase):
    def test_copilot_translation_client_is_removed(self):
        root = Path(__file__).resolve().parents[1]
        self.assertFalse((root / "scripts" / "copilot_translation.py").exists())
        workflow = (root / ".github" / "workflows" / "translation-agent.yml").read_text(encoding="utf-8")
        self.assertNotIn("copilot-requests", workflow)
        self.assertNotIn("Install GitHub Copilot CLI", workflow)


if __name__ == "__main__":
    unittest.main()
