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
            {"role": "system", "content": "Translate accurately into Italian and follow the requested structured output exactly."},
            {"role": "user", "content": prompt},
        ]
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
    message = choices[0].get("message") if isinstance(choices, list) and choices else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise WorkersAIInvocationError("Workers AI response did not contain text")
    return content.strip()
