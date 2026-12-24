#!/usr/bin/env python3
"""Run Copilot CLI as a text-only translator with no repository/tool access."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Callable


class CopilotInvocationError(RuntimeError):
    pass


def run_copilot_prompt(
    prompt: str,
    *,
    executable: str = "copilot",
    timeout: int = 240,
    environ: dict[str, str] | None = None,
    runner: Callable = subprocess.run,
) -> str:
    if not prompt.strip():
        raise ValueError("Copilot prompt cannot be empty")
    source_env = dict(os.environ if environ is None else environ)
    if not source_env.get("GITHUB_TOKEN"):
        raise CopilotInvocationError("GITHUB_TOKEN is required for included Copilot access")

    # Do not inherit credentials, blanket permissions, or repository-controlled
    # prompt-mode extensions/hooks/MCP configuration.
    for name in (
        "GH_TOKEN", "COPILOT_GITHUB_TOKEN", "COPILOT_ALLOW_ALL",
        "COPILOT_ASSISTED_APPROVAL", "GITHUB_COPILOT_PROMPT_MODE_EXTENSIONS",
        "GITHUB_COPILOT_PROMPT_MODE_REPO_HOOKS", "GITHUB_COPILOT_PROMPT_MODE_WORKSPACE_MCP",
    ):
        source_env.pop(name, None)
    source_env["COPILOT_AUTO_UPDATE"] = "false"
    source_env["COPILOT_MCP_TOOL_CACHE"] = "false"

    # Use an empty working directory and an empty tool allow-list. The model
    # receives only the prompt text; it cannot read or modify the checkout.
    # The 30-credit per-response cap is a soft limit; the account-level
    # additional-usage budget must independently be set to $0.
    with tempfile.TemporaryDirectory(prefix="cinefex-copilot-") as temporary:
        isolated = Path(temporary)
        source_env["COPILOT_HOME"] = str(isolated / "home")
        source_env["COPILOT_CACHE_HOME"] = str(isolated / "cache")
        command = [
            executable, "-p", prompt, "-s", "--no-auto-update",
            "--max-ai-credits=30",
            "--available-tools=", "--disable-builtin-mcps", "--disable-client-telemetry",
        ]
        try:
            result = runner(
                command,
                cwd=temporary,
                env=source_env,
                text=True,
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise CopilotInvocationError("Copilot request timed out; no translation checkpoint was written") from exc
        except OSError as exc:
            raise CopilotInvocationError(f"Copilot CLI could not start: {exc}") from exc

    if result.returncode != 0:
        # Never echo stderr: it can contain prompt fragments or environment diagnostics.
        raise CopilotInvocationError(f"Copilot CLI failed with exit code {result.returncode}")
    response = (result.stdout or "").strip()
    if not response:
        raise CopilotInvocationError("Copilot CLI returned an empty response")
    return response
