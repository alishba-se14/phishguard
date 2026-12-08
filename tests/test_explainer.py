"""Unit tests for the Gemini explainer and built-in fallback."""

import unittest

from src.explainer import build_fallback_warning, generate_warning


class _FakeModels:
    def __init__(self, text: str = "", should_raise: bool = False) -> None:
        self._text = text
        self._should_raise = should_raise

    def generate_content(self, model: str, contents: str):
        if self._should_raise:
            raise RuntimeError("API error")

        class _Resp:
            def __init__(self, value: str) -> None:
                self.text = value

        return _Resp(self._text)


class _FakeClient:
    def __init__(self, text: str = "", should_raise: bool = False) -> None:
        self.models = _FakeModels(text=text, should_raise=should_raise)


class TestExplainer(unittest.TestCase):
    def test_missing_api_key_uses_fallback(self) -> None:
        text, used_fallback = generate_warning(
            url="https://www.wikipedia.org/wiki/Phishing",
            verdict="Safe",
            confidence=0.92,
            top_features=["HTTPS in link", "Link length", "Subdomain depth"],
            api_key="",
        )
        self.assertTrue(used_fallback)
        self.assertIn("92%", text)
        self.assertIn("HTTPS in link", text)

    def test_gemini_error_uses_fallback(self) -> None:
        text, used_fallback = generate_warning(
            url="http://192.168.1.45/login",
            verdict="Phishing",
            confidence=0.88,
            top_features=["IP address as host", "@ symbol in link", "HTTPS in link"],
            api_key="test-key",
            client_factory=lambda _k: _FakeClient(should_raise=True),
        )
        self.assertTrue(used_fallback)
        self.assertIn("IP address as host", text)

    def test_empty_gemini_response_uses_fallback(self) -> None:
        text, used_fallback = generate_warning(
            url="https://bit.ly/demo",
            verdict="Not sure",
            confidence=0.55,
            top_features=["Link shortener", "Link length", "HTTPS in link"],
            api_key="test-key",
            client_factory=lambda _k: _FakeClient(text="   "),
        )
        self.assertTrue(used_fallback)
        self.assertIn("Link shortener", text)

    def test_valid_gemini_response_is_returned(self) -> None:
        expected = (
            "This link uses a raw IP address instead of a domain name. "
            "Avoid signing in here and visit the official website directly."
        )
        text, used_fallback = generate_warning(
            url="http://192.168.1.45/login",
            verdict="Phishing",
            confidence=0.91,
            top_features=["IP address as host", "@ symbol in link", "HTTPS in link"],
            api_key="test-key",
            client_factory=lambda _k: _FakeClient(text=expected),
        )
        self.assertFalse(used_fallback)
        self.assertEqual(text, expected)

    def test_fallback_warning_handles_all_verdicts(self) -> None:
        for verdict in ["Phishing", "Safe", "Not sure"]:
            msg = build_fallback_warning(verdict, 0.75, ["Link length"])
            self.assertIn("75%", msg)


if __name__ == "__main__":
    unittest.main()