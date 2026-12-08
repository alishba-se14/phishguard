"""Unit tests for src/llm_warning.py matching Task N7 and Section 4.1."""

import unittest
from unittest.mock import patch

from src.llm_warning import EXPLAIN, _cache, generate_warning
from src.url_features import FEATURE_COLUMNS


class _FakeResp:
    def __init__(self, text: str) -> None:
        self.text = text


class _FakeModels:
    def __init__(self, text: str = "", should_raise: bool = False) -> None:
        self._text = text
        self._should_raise = should_raise

    def generate_content(self, model: str, contents: str):
        if self._should_raise:
            raise RuntimeError("API failure")
        return _FakeResp(self._text)


class _FakeClient:
    def __init__(self, text: str = "", should_raise: bool = False) -> None:
        self.models = _FakeModels(text=text, should_raise=should_raise)


class TestLlmWarning(unittest.TestCase):
    def setUp(self) -> None:
        _cache.clear()

    def test_explain_covers_all_10_features(self) -> None:
        self.assertEqual(set(EXPLAIN.keys()), set(FEATURE_COLUMNS))

    def test_fallback_when_api_fails(self) -> None:
        feats = [
            {"name": "Prefix_Suffix", "value": -1},
            {"name": "SSLfinal_State", "value": -1},
            {"name": "having_At_Symbol", "value": -1},
        ]
        with patch("src.llm_warning.st.secrets", {"GEMINI_API_KEY": "INVALID"}), patch(
            "src.llm_warning.genai.Client", return_value=_FakeClient(should_raise=True)
        ):
            out = generate_warning("http://a-b.com/@x", "Phishing", 0.93, feats, use_cache=False)

        self.assertEqual(out["source"], "fallback")
        self.assertEqual(out["error"], "RuntimeError")
        self.assertIn("dash", out["text"])

    def test_llm_and_cache_paths(self) -> None:
        feats = [
            {"name": "URL_Length", "value": 1},
            {"name": "SSLfinal_State", "value": 1},
            {"name": "Prefix_Suffix", "value": 1},
        ]
        msg = "This link uses a standard web address and secure connection. Continue only if you expected this site."
        with patch("src.llm_warning.st.secrets", {"GEMINI_API_KEY": "test-key"}), patch(
            "src.llm_warning.genai.Client", return_value=_FakeClient(text=msg)
        ):
            out1 = generate_warning("https://www.google.com", "Safe", 0.97, feats, use_cache=True)
            out2 = generate_warning("https://www.google.com", "Safe", 0.97, feats, use_cache=True)

        self.assertEqual(out1["source"], "llm")
        self.assertIsNone(out1["error"])
        self.assertEqual(out1["text"], msg)
        self.assertEqual(out2["source"], "cache")
        self.assertEqual(out2["text"], msg)


if __name__ == "__main__":
    unittest.main()