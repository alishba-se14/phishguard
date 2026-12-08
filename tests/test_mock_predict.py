"""Unit tests for src/mock_predict.py matching Section 4.1 contract."""

import unittest

from src.mock_predict import predict_url
from src.url_features import FEATURE_COLUMNS


class TestMockPredict(unittest.TestCase):
    def test_safe_url_contract(self) -> None:
        res = predict_url("https://www.google.com")
        self.assertTrue(res["ok"])
        self.assertIsNone(res["error"])
        self.assertEqual(res["url"], "https://www.google.com")
        self.assertEqual(res["verdict"], "Safe")
        self.assertTrue(0.5 <= res["confidence"] <= 1.0)
        self.assertTrue(0.0 <= res["phishing_probability"] <= 1.0)
        self.assertEqual(list(res["features"].keys()), FEATURE_COLUMNS)
        self.assertEqual(len(res["top_features"]), 3)
        for item in res["top_features"]:
            self.assertEqual(set(item.keys()), {"name", "value"})
            self.assertIn(item["name"], FEATURE_COLUMNS)

    def test_phishing_url_contract(self) -> None:
        url = "http://paypal-secure-login.verify-account.example-bank.com.xyz/update@confirm"
        res = predict_url(url)
        self.assertTrue(res["ok"])
        self.assertEqual(res["verdict"], "Phishing")
        self.assertEqual(len(res["top_features"]), 3)
        self.assertIn(res["verdict"], {"Phishing", "Safe"})

    def test_never_returns_not_sure(self) -> None:
        res = predict_url("https://bit.ly/3xYzAbC")
        self.assertTrue(res["ok"])
        self.assertIn(res["verdict"], {"Phishing", "Safe"})

    def test_invalid_input_returns_ok_false_and_never_raises(self) -> None:
        res = predict_url("   ")
        self.assertFalse(res["ok"])
        self.assertTrue(res["error"])


if __name__ == "__main__":
    unittest.main()