import subprocess
import unittest
from unittest.mock import patch

from copilot_translation import CopilotInvocationError, run_copilot_prompt


class CopilotClientTests(unittest.TestCase):
    def test_requires_github_token_without_invoking_cli(self):
        with patch("copilot_translation.subprocess.run") as runner:
            with self.assertRaisesRegex(CopilotInvocationError, "GITHUB_TOKEN"):
                run_copilot_prompt("Translate.", environ={})
            runner.assert_not_called()

    def test_invokes_cli_in_empty_directory_with_no_available_tools_and_credit_cap(self):
        def fake_run(command, **kwargs):
            self.assertIn("--available-tools=", command)
            self.assertIn("--disable-builtin-mcps", command)
            self.assertIn("--disable-client-telemetry", command)
            self.assertIn("--max-ai-credits=30", command)
            self.assertEqual(command[0:2], ["copilot", "-p"])
            self.assertEqual(command[2], "Translate only this supplied text.")
            self.assertFalse(kwargs["env"].get("COPILOT_ALLOW_ALL"))
            self.assertFalse(kwargs["env"].get("GH_TOKEN"))
            self.assertEqual(kwargs["env"]["COPILOT_AUTO_UPDATE"], "false")
            self.assertNotEqual(kwargs["cwd"], ".")
            self.assertFalse(kwargs["env"]["COPILOT_HOME"].startswith(str(__import__("pathlib").Path.cwd())))
            return subprocess.CompletedProcess(command, 0, stdout='{"pages":[]}', stderr="")
        response = run_copilot_prompt(
            "Translate only this supplied text.",
            environ={"GITHUB_TOKEN": "test-token", "COPILOT_ALLOW_ALL": "true", "GH_TOKEN": "other"},
            runner=fake_run,
        )
        self.assertEqual(response, '{"pages":[]}')

    def test_nonzero_cli_exit_fails_without_exposing_stderr(self):
        def fake_run(command, **kwargs):
            return subprocess.CompletedProcess(command, 1, stdout="", stderr="private diagnostic")
        with self.assertRaisesRegex(CopilotInvocationError, "exit code 1") as caught:
            run_copilot_prompt("Translate.", environ={"GITHUB_TOKEN": "test-token"}, runner=fake_run)
        self.assertNotIn("private diagnostic", str(caught.exception))

    def test_timeout_fails_without_checkpoint(self):
        def fake_run(command, **kwargs):
            raise subprocess.TimeoutExpired(command, 1)
        with self.assertRaisesRegex(CopilotInvocationError, "timed out"):
            run_copilot_prompt("Translate.", environ={"GITHUB_TOKEN": "test-token"}, runner=fake_run)


if __name__ == "__main__":
    unittest.main()
