"""Unit tests for URL validation and URL feature extraction."""

import unittest

from src import config
from src.url_features import FEATURE_COLUMNS
from src.validation import (
    check_feature_alignment,
    extract_url_features,
    validate_url,
)


class TestUrlValidation(unittest.TestCase):
    def test_empty_and_whitespace_fail(self) -> None:
        for bad in ["", "   ", "\t\n"]:
            ok, normalized, err = validate_url(bad)
            self.assertFalse(ok)
            self.assertEqual(normalized, "")
            self.assertTrue(err)

    def test_too_long_url_fails(self) -> None:
        long_url = "https://example.com/" + ("a" * config.MAX_URL_LENGTH)
        ok, _, err = validate_url(long_url)
        self.assertFalse(ok)
        self.assertIn(str(config.MAX_URL_LENGTH), err)

    def test_spaces_inside_url_fail(self) -> None:
        ok, _, err = validate_url("https://example.com/my login")
        self.assertFalse(ok)
        self.assertIn("spaces", err.lower())

    def test_unsupported_schemes_fail(self) -> None:
        for bad in [
            "javascript:alert(1)",
            "data:text/html,<h1>hi</h1>",
            "ftp://files.example.com/a.zip",
            "file:///C:/Windows/System32",
        ]:
            ok, _, _ = validate_url(bad)
            self.assertFalse(ok)

    def test_invalid_hostname_fails(self) -> None:
        for bad in ["not-a-url", "https://localhost", "https://example..com", "http://"]:
            ok, _, _ = validate_url(bad)
            self.assertFalse(ok)

    def test_valid_urls_and_normalization(self) -> None:
        ok, normalized, err = validate_url("  www.wikipedia.org/wiki/Phishing  ")
        self.assertTrue(ok)
        self.assertEqual(normalized, "https://www.wikipedia.org/wiki/Phishing")
        self.assertEqual(err, "")

        ok2, normalized2, err2 = validate_url("http://192.168.1.45/login")
        self.assertTrue(ok2)
        self.assertEqual(normalized2, "http://192.168.1.45/login")
        self.assertEqual(err2, "")


class TestUrlFeatures(unittest.TestCase):
    def test_feature_alignment_matches_url_features(self) -> None:
        features = extract_url_features("https://www.wikipedia.org/wiki/Phishing")
        self.assertTrue(check_feature_alignment(features))
        self.assertEqual(len(features), len(FEATURE_COLUMNS))

    def test_safe_url_signals(self) -> None:
        features = extract_url_features("https://www.wikipedia.org/wiki/Phishing")
        self.assertEqual(features["having_IP_Address"], 1)
        self.assertEqual(features["URL_Length"], 1)
        self.assertEqual(features["Shortining_Service"], 1)
        self.assertEqual(features["having_At_Symbol"], 1)
        self.assertEqual(features["double_slash_redirecting"], 1)
        self.assertEqual(features["Prefix_Suffix"], 1)
        self.assertEqual(features["having_Sub_Domain"], 1)
        self.assertEqual(features["SSLfinal_State"], 1)
        self.assertEqual(features["port"], 1)
        self.assertEqual(features["HTTPS_token"], 1)

    def test_suspicious_url_signals(self) -> None:
        url = (
            "http://192.168.1.45:8080/login@https-verify.account-update.sub.a.b.tk"
            "//redirect?token=" + ("x" * 50)
        )
        features = extract_url_features(url)
        self.assertEqual(features["having_IP_Address"], -1)
        self.assertEqual(features["URL_Length"], -1)
        self.assertEqual(features["having_At_Symbol"], -1)
        self.assertEqual(features["double_slash_redirecting"], -1)
        self.assertEqual(features["SSLfinal_State"], -1)
        self.assertEqual(features["port"], -1)

    def test_shortener_dash_subdomain_and_https_token(self) -> None:
        short_features = extract_url_features("https://bit.ly/3abcXYZ")
        self.assertEqual(short_features["Shortining_Service"], -1)

        lookalike = extract_url_features("https://https-secure-login.a.b.example.com/signin")
        self.assertEqual(lookalike["Prefix_Suffix"], -1)
        self.assertEqual(lookalike["having_Sub_Domain"], -1)
        self.assertEqual(lookalike["HTTPS_token"], -1)


if __name__ == "__main__":
    unittest.main()