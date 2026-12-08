"""Unit tests for Task N4 (validation.py) and Task N5 (url_features.py)."""

import unittest

from src.url_features import FEATURE_COLUMNS, extract_features
from src.validation import validate_url


class TestValidateUrl(unittest.TestCase):
    def test_manual_quick_cases(self) -> None:
        ok1, u1, m1 = validate_url("")
        self.assertFalse(ok1)
        self.assertEqual(u1, "")
        self.assertIn("paste a link first", m1.lower())

        ok2, u2, m2 = validate_url("hello how are you")
        self.assertFalse(ok2)
        self.assertEqual(u2, "")
        self.assertIn("cannot contain spaces", m2.lower())

        ok3, u3, m3 = validate_url("bit.ly/3xYzAbC")
        self.assertTrue(ok3)
        self.assertEqual(u3, "bit.ly/3xYzAbC")
        self.assertEqual(m3, "")

        ok4, u4, m4 = validate_url("ftp://a.com")
        self.assertFalse(ok4)
        self.assertEqual(u4, "")
        self.assertIn("http or https", m4.lower())

    def test_too_long_and_missing_dot(self) -> None:
        ok_long, _, msg_long = validate_url("https://example.com/" + ("a" * 2100))
        self.assertFalse(ok_long)
        self.assertIn("too long", msg_long.lower())

        ok_dot, _, msg_dot = validate_url("https://localhost")
        self.assertFalse(ok_dot)
        self.assertTrue(msg_dot)


class TestExtractFeatures(unittest.TestCase):
    def test_manual_quick_cases(self) -> None:
        safe = extract_features("https://www.google.com")
        self.assertEqual(list(safe.keys()), FEATURE_COLUMNS)
        self.assertTrue(all(v == 1 for v in safe.values()))

        bad = extract_features("http://185.23.4.9//a@b.com")
        self.assertEqual(bad["having_IP_Address"], -1)
        self.assertEqual(bad["having_At_Symbol"], -1)
        self.assertEqual(bad["double_slash_redirecting"], -1)
        self.assertEqual(bad["SSLfinal_State"], -1)

    def test_empty_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            extract_features("   ")


if __name__ == "__main__":
    unittest.main()