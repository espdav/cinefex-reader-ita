#!/usr/bin/env python3
"""Cloudflare Workers AI text-only translation client."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Callable

ENDPOINT = "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/google/gemma-4-26b-a4b-it"


class WorkersAIInvocationError(RuntimeError):
    pass


def run_workers_ai_prompt(
    prompt: str,
    *,
    environ: dict[str, str] | None = None,
    opener: Callable = urllib.request.urlopen,
    timeout: int = 240,
) -> str:
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Workers AI prompt cannot be empty")
    env = os.environ if environ is None else environ
    token = env.get("CLOUDFLARE_API_TOKEN", "")
    account_id = env.get("CLOUDFLARE_ACCOUNT_ID", "")
    if not token or not account_id:
        raise WorkersAIInvocationError("CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID are required")

    body = json.dumps({
        "messages": [
            {"role": "system", "content": "Follow the user's request exactly and return only the requested content."},
            {"role": "user", "content": prompt},
        ],
        # Gemma 4 supports JSON response formatting; production prompts require
        # machine-readable JSON, especially the iterative editorial reviewer.
        "max_completion_tokens": 8192,
        "response_format": {"type": "json_object"},
    }, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        ENDPOINT.format(account_id=account_id),
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        response = opener(request, timeout=timeout)
        with response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise WorkersAIInvocationError("Workers AI quota/rate limit reached; no retry attempted") from None
        raise WorkersAIInvocationError(f"Workers AI HTTP error {exc.code}; no checkpoint was written") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise WorkersAIInvocationError("Workers AI network request failed or timed out; no checkpoint was written") from None

    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise WorkersAIInvocationError("Workers AI returned invalid JSON") from None
    if not isinstance(data, dict) or data.get("success") is False:
        raise WorkersAIInvocationError("Workers AI response reported failure")
    result = data.get("result")
    choices = result.get("choices") if isinstance(result, dict) else None
    choice = choices[0] if isinstance(choices, list) and choices else None
    if isinstance(choice, dict) and choice.get("finish_reason") == "length":
        raise WorkersAIInvocationError("Workers AI completion reached max_completion_tokens; no checkpoint was written")
    message = choice.get("message") if isinstance(choice, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise WorkersAIInvocationError("Workers AI response did not contain text")
    return content.strip()

def probe_workers_ai(*, environ: dict[str, str] | None = None, opener: Callable = urllib.request.urlopen) -> None:
    """Make one harmless, tiny request and validate the provider without touching repository data."""
    marker = "CINEFEX_WORKERS_AI_OK"
    response = run_workers_ai_prompt(
        "Return exactly this marker, unchanged and without translation: " + marker,
        environ=environ,
        opener=opener,
        timeout=60,
    )
    if marker not in response:
        raise WorkersAIInvocationError("Workers AI probe returned an unexpected response")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", required=True,
                        help="send one minimal provider check; never read or write project files")
    parser.parse_args()
    probe_workers_ai()
    print(json.dumps({"probe": "success", "model": "@cf/google/gemma-4-26b-a4b-it", "repository_writes": False}))
