"""Unit tests for the mock predictor used before Phase 7 integration."""

import unittest

from src.mock_predictor import build_basic_warning, predict_url


class TestMockPredictor(unittest.TestCase):
    def test_safe_example_prediction(self) -> None:
        result = predict_url("https://www.wikipedia.org/wiki/Phishing")
        self.assertEqual(result["verdict"], "Safe")
        self.assertTrue(0.0 <= result["confidence"] <= 1.0)
        self.assertEqual(len(result["top_features"]), 3)
        self.assertTrue(result["is_mock"])

    def test_suspicious_example_prediction(self) -> None:
        url = (
            "http://192.168.1.45:8080/login@https-verify-account.a.b.c.tk"
            "//redirect?session=" + ("x" * 40)
        )
        result = predict_url(url)
        self.assertEqual(result["verdict"], "Phishing")
        self.assertTrue(0.0 <= result["confidence"] <= 1.0)
        self.assertEqual(len(result["top_features"]), 3)
        self.assertTrue(result["is_mock"])

    def test_mixed_signals_can_return_not_sure(self) -> None:
        url = "http://bit.ly/a-b-c"
        result = predict_url(url)
        self.assertIn(result["verdict"], {"Safe", "Not sure", "Phishing"})
        self.assertEqual(len(result["top_features"]), 3)

    def test_basic_warning_mentions_features(self) -> None:
        warning = build_basic_warning("Phishing", ["IP address as host", "@ symbol in link"])
        self.assertIn("IP address as host", warning)


if __name__ == "__main__":
    unittest.main()