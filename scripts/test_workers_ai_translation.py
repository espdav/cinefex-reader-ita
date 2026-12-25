import json
import urllib.error
import unittest
from unittest.mock import patch

from workers_ai_translation import WorkersAIInvocationError, probe_workers_ai, run_workers_ai_prompt


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.data


class WorkersAITests(unittest.TestCase):
    env = {"CLOUDFLARE_API_TOKEN": "secret", "CLOUDFLARE_ACCOUNT_ID": "acct"}

    def test_missing_credentials_no_request(self):
        with patch("workers_ai_translation.urllib.request.urlopen") as opener:
            with self.assertRaises(WorkersAIInvocationError):
                run_workers_ai_prompt("Translate.", environ={})
            opener.assert_not_called()

    def test_response_parsing_and_authentication(self):
        seen = {}

        def fake_open(request, timeout):
            seen["auth"] = request.get_header("Authorization")
            seen["body"] = json.loads(request.data)
            return FakeResponse(json.dumps({
                "success": True,
                "result": {"choices": [{"message": {"content": "tradotto"}, "finish_reason": "stop"}]},
            }).encode())

        self.assertEqual(
            run_workers_ai_prompt("prompt", environ=self.env, opener=fake_open),
            "tradotto",
        )
        self.assertEqual(seen["auth"], "Bearer secret")
        self.assertEqual(seen["body"]["messages"][-1]["content"], "prompt")
        self.assertEqual(seen["body"]["response_format"], {"type": "json_object"})
        self.assertEqual(seen["body"]["max_completion_tokens"], 8192)


    def test_output_token_limit_fails_closed(self):
        def fake_open(request, timeout):
            return FakeResponse(json.dumps({
                "success": True,
                "result": {"choices": [{
                    "message": {"content": '{"pages":[]}'},
                    "finish_reason": "length",
                }]},
            }).encode())

        with self.assertRaisesRegex(WorkersAIInvocationError, "max_completion_tokens"):
            run_workers_ai_prompt("Translate.", environ=self.env, opener=fake_open)

    def test_http_429_fails_without_retry(self):
        calls = []

        def fake_open(request, timeout):
            calls.append(1)
            raise urllib.error.HTTPError(request.full_url, 429, "limited", {}, None)

        with self.assertRaisesRegex(WorkersAIInvocationError, "no retry"):
            run_workers_ai_prompt("Translate.", environ=self.env, opener=fake_open)
        self.assertEqual(len(calls), 1)

    def test_invalid_json_fails_closed(self):
        with self.assertRaisesRegex(WorkersAIInvocationError, "invalid JSON"):
            run_workers_ai_prompt(
                "Translate.", environ=self.env,
                opener=lambda *args, **kwargs: FakeResponse(b"not-json"),
            )

    def test_timeout_redacts_details(self):
        def fake_open(*args, **kwargs):
            raise TimeoutError("secret diagnostic")

        with self.assertRaises(WorkersAIInvocationError) as caught:
            run_workers_ai_prompt("Translate.", environ=self.env, opener=fake_open)
        self.assertNotIn("secret", str(caught.exception))

    def test_probe_uses_only_fixed_marker_and_never_exposes_response(self):
        seen = {}

        def fake_open(request, timeout):
            seen["body"] = json.loads(request.data)
            return FakeResponse(json.dumps({
                "success": True,
                "result": {"choices": [{"message": {"content": "CINEFEX_WORKERS_AI_OK"}}]},
            }).encode())

        self.assertIsNone(probe_workers_ai(environ=self.env, opener=fake_open))
        prompt = seen["body"]["messages"][-1]["content"]
        self.assertIn("CINEFEX_WORKERS_AI_OK", prompt)
        self.assertNotIn("Cinefex", prompt.replace("CINEFEX", ""))

    def test_probe_rejects_unexpected_model_response(self):
        def fake_open(request, timeout):
            return FakeResponse(json.dumps({
                "success": True,
                "result": {"choices": [{"message": {"content": "other"}}]},
            }).encode())

        with self.assertRaisesRegex(WorkersAIInvocationError, "unexpected response"):
            probe_workers_ai(environ=self.env, opener=fake_open)


if __name__ == "__main__":
    unittest.main()
