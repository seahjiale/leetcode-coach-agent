import os
import unittest
from unittest.mock import patch

from app.knowledge_base import retrieve_context


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    @property
    def ok(self):
        return self.status_code < 400

    def raise_for_status(self):
        if not self.ok:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


class RetrieveContextTests(unittest.TestCase):
    def test_retrieve_context_uses_minimal_retrieve_payload(self):
        with patch.dict(os.environ, {
            "SEARCH_ENDPOINT": "https://example.search.windows.net",
            "SEARCH_KEY": "fake-key",
            "SEARCH_KB_NAME": "fake-kb",
        }, clear=False):
            captured = {}

            def fake_post(url, headers, json, timeout):
                captured["url"] = url
                captured["headers"] = headers
                captured["json"] = json
                captured["timeout"] = timeout
                return FakeResponse(payload={"response": [{"content": [{"text": "pattern snippet"}]}]})

            with patch("app.knowledge_base.requests.post", side_effect=fake_post):
                result = retrieve_context("two sum")

        self.assertIn("pattern snippet", result)
        self.assertIn("2026-05-01-preview", captured["url"])
        self.assertIn("intents", captured["json"])
        self.assertEqual(captured["json"]["intents"][0]["query"], "two sum")

    def test_retrieve_context_ignores_unsupported_knowledge_source_errors(self):
        with patch.dict(os.environ, {
            "SEARCH_ENDPOINT": "https://example.search.windows.net",
            "SEARCH_KEY": "fake-key",
            "SEARCH_KB_NAME": "fake-kb",
        }, clear=False):
            error_body = {
                "error": {
                    "code": "",
                    "message": "Knowledge source 'leetcode-patterns' has kind 'file' which is not supported in this API version. Supported kinds are: searchIndex, azureBlob, web, indexedOneLake."
                }
            }

            class ErrorResponse(FakeResponse):
                @property
                def ok(self):
                    return False

                def raise_for_status(self):
                    raise RuntimeError("400 Client Error: Bad Request")

                def json(self):
                    return error_body

            with patch("app.knowledge_base.requests.post", return_value=ErrorResponse(status_code=400, payload=error_body, text='{"error":{...}}"')):
                with patch("builtins.print") as mock_print:
                    result = retrieve_context("two sum")

        self.assertEqual(result, "")
        self.assertFalse(mock_print.called)


if __name__ == "__main__":
    unittest.main()
