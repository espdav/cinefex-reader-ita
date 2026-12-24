import json
import urllib.error
import unittest
from unittest.mock import patch

from workers_ai_translation import WorkersAIInvocationError, run_workers_ai_prompt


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
                "result": {"choices": [{"message": {"content": "tradotto"}}]},
            }).encode())

        self.assertEqual(
            run_workers_ai_prompt("prompt", environ=self.env, opener=fake_open),
            "tradotto",
        )
        self.assertEqual(seen["auth"], "Bearer secret")
        self.assertEqual(seen["body"]["messages"][-1]["content"], "prompt")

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


if __name__ == "__main__":
    unittest.main()
