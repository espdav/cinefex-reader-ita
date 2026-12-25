#!/usr/bin/env python3
"""Isolated synthetic-only provider evaluation for RD-14; never reads repository articles."""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

GEMINI_MODEL = "gemini-3.5-flash-lite"
SAMPLE = """To create the miniature city, the effects team photographed a 1:24-scale model on a motion-control stage. The camera made three repeatable passes: a clean plate, a pass with the miniature illuminated from below, and a pass with the model's windows lit individually. Artists then used optical compositing to combine the passes, adding smoke elements shot separately against black. The matte painting extended the skyline beyond the physical set, while matchmoving aligned the digital extension with the camera move. A 2.4-metre wire rig was removed frame by frame; the wire itself was never painted out on the original negative. The character animation used 12 seconds of motion capture (mocap), but the facial performance was hand-keyed. The final shot had to preserve the actor's eyeline, the 180-degree screen direction, and the 24 fps cadence. As supervisor Elena Rossi explained, 'The illusion works only if every layer obeys the same camera geometry.'"""

PROMPT = """Translate the following VFX editorial passage into Italian.
Preserve every fact, sentence, quotation, name, number, ratio, measurement and sequence.
Do not summarize, omit, add, explain, or rewrite the technical meaning.
Keep these established terms in English exactly as written: mocap, motion capture, motion-control, matte painting, matchmoving, compositing.
Use natural, precise Italian with the register of a specialist film-effects magazine.
Return only the complete Italian translation.

SOURCE TEXT:
""" + SAMPLE


def save(path: str, data: dict) -> None:
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def quality_checks(text: str) -> dict:
    required = ["mocap", "motion capture", "motion-control", "matte painting", "matchmoving", "compositing", "1:24", "2.4", "180", "24", "Elena Rossi"]
    missing = [term for term in required if term.casefold() not in text.casefold()]
    ratio = len(text) / max(1, len(SAMPLE))
    return {
        "missing_protected_terms_or_facts": missing,
        "length_ratio_vs_source": round(ratio, 3),
        "length_ratio_plausible": 0.55 <= ratio <= 1.6,
        "starts_with_explanation": text.strip().casefold().startswith(("ecco la traduzione", "here is the translation", "translation:")),
    }


def request_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 120) -> tuple[dict, float]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})}, method="POST")
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    return result, time.perf_counter() - start


def run_gemini() -> dict:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return {"status": "SKIPPED", "reason": "Repository secret GEMINI_API_KEY is not configured; no request was sent."}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": PROMPT}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2048},
    }
    try:
        result, elapsed = request_json(url, payload, {"x-goog-api-key": key})
        candidates = result.get("candidates") or []
        if not candidates:
            return {"status": "ERROR", "reason": "No candidate returned", "elapsed_seconds": round(elapsed, 2)}
        candidate = candidates[0]
        parts = candidate.get("content", {}).get("parts", [])
        translation = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return {
            "status": "OK" if translation.strip() else "EMPTY",
            "model": GEMINI_MODEL,
            "elapsed_seconds": round(elapsed, 2),
            "finish_reason": candidate.get("finishReason"),
            "usage": result.get("usageMetadata", {}),
            "translation": translation,
            "checks": quality_checks(translation),
        }
    except urllib.error.HTTPError as exc:
        # Never print request headers, credentials, or the full request.
        detail = exc.read(2048).decode("utf-8", "replace")
        return {"status": "HTTP_ERROR", "http_status": exc.code, "detail": detail[:1200]}
    except Exception as exc:
        return {"status": "ERROR", "reason": f"{type(exc).__name__}: {exc}"}


def run_local(endpoint: str) -> dict:
    payload = {
        "model": "Hy-MT3-7B",
        "messages": [{"role": "user", "content": PROMPT}],
        "temperature": 0.2,
        "top_p": 0.6,
        "top_k": 20,
        "repeat_penalty": 1.05,
        "max_tokens": 2048,
        "stream": False,
    }
    try:
        result, elapsed = request_json(endpoint.rstrip("/") + "/v1/chat/completions", payload, timeout=600)
        choices = result.get("choices") or []
        if not choices:
            return {"status": "ERROR", "reason": "No completion returned", "elapsed_seconds": round(elapsed, 2)}
        translation = choices[0].get("message", {}).get("content", "")
        usage = result.get("usage", {})
        tokens = usage.get("completion_tokens", 0)
        return {
            "status": "OK" if translation.strip() else "EMPTY",
            "model": "tencent/Hy-MT3-7B-GGUF:Q4_K_M",
            "elapsed_seconds": round(elapsed, 2),
            "completion_tokens": tokens,
            "tokens_per_second": round(tokens / elapsed, 2) if tokens and elapsed else None,
            "translation": translation,
            "checks": quality_checks(translation),
        }
    except urllib.error.HTTPError as exc:
        detail = exc.read(2048).decode("utf-8", "replace")
        return {"status": "HTTP_ERROR", "http_status": exc.code, "detail": detail[:1200]}
    except Exception as exc:
        return {"status": "ERROR", "reason": f"{type(exc).__name__}: {exc}"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=("gemini", "hy-mt3"), required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080")
    args = parser.parse_args()
    result = run_gemini() if args.provider == "gemini" else run_local(args.endpoint)
    save(args.output, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("status") in ("OK", "SKIPPED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
