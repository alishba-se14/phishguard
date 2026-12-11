"""End-to-end smoke tests matching Section 4.3 of the PhishGuard manual."""

import unittest
from pathlib import Path
from unittest.mock import patch

from src.llm_warning import generate_warning
from src.validation import validate_url

MODEL_FILE = Path(__file__).resolve().parent.parent / "models" / "phishguard_rf.pkl"


class TestEndToEnd(unittest.TestCase):
    def test_case_4_invalid_inputs_rejected_before_model(self) -> None:
        for bad in ["hello how are you", "", "   ", "https://example.com/" + ("a" * 2100)]:
            ok, cleaned, err = validate_url(bad)
            self.assertFalse(ok)
            self.assertEqual(cleaned, "")
            self.assertTrue(err)

    @unittest.skipUnless(MODEL_FILE.exists(), "Real model file models/phishguard_rf.pkl not present")
    def test_cases_1_to_3_and_5_real_pipeline_with_fallback(self) -> None:
        from src.predict import predict_url

        test_urls = [
            "https://www.google.com",
            "http://paypal-secure-login.verify-account.example-bank.com.xyz/update@confirm",
            "bit.ly/3xYzAbC",
        ]
        for raw in test_urls:
            ok, cleaned, err = validate_url(raw)
            self.assertTrue(ok, msg=err)

            res = predict_url(cleaned)
            self.assertTrue(res["ok"], msg=res.get("error"))
            self.assertIn(res["verdict"], {"Phishing", "Safe"})
            self.assertTrue(0.5 <= res["confidence"] <= 1.0)
            self.assertEqual(len(res["top_features"]), 3)

            with patch("src.llm_warning.st.secrets", {"GEMINI_API_KEY": "INVALID"}):
                warn = generate_warning(
                    cleaned,
                    res["verdict"],
                    res["confidence"],
                    res["top_features"],
                    use_cache=False,
                )
            self.assertEqual(warn["source"], "fallback")
            self.assertTrue(warn["text"])


if __name__ == "__main__":
    unittest.main()