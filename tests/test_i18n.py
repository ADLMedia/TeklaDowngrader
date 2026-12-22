# -*- coding: utf-8 -*-
"""Unit tests for 20-language i18n module."""

import os
import re
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SRC = os.path.join(_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tekla_downgrader import i18n  # noqa: E402

_PLACEHOLDER_RX = re.compile(r"\{([a-zA-Z0-9_]+)\}")


class TestI18n(unittest.TestCase):
    def test_language_count_and_registry(self):
        self.assertEqual(len(i18n.LANGUAGES), 20)
        codes = [code for code, _, _ in i18n.LANGUAGES]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertEqual(set(codes), set(i18n.TRANSLATIONS.keys()))

    def test_exact_key_and_placeholder_parity(self):
        en_table = i18n.TRANSLATIONS["en"]
        en_keys = set(en_table.keys())
        self.assertGreaterEqual(len(en_keys), 40)

        for code, _, _ in i18n.LANGUAGES:
            table = i18n.TRANSLATIONS[code]
            self.assertEqual(
                set(table.keys()),
                en_keys,
                f"Key mismatch in language '{code}'",
            )
            for k, v in table.items():
                self.assertIsInstance(v, str)
                self.assertTrue(v.strip(), f"Empty translation for {code}.{k}")
                en_ph = set(_PLACEHOLDER_RX.findall(en_table[k]))
                cur_ph = set(_PLACEHOLDER_RX.findall(v))
                self.assertEqual(
                    cur_ph,
                    en_ph,
                    f"Placeholder mismatch in {code}.{k}: expected {en_ph}, got {cur_ph}",
                )

    def test_locale_detection_and_rtl(self):
        self.assertEqual(i18n.detect_system_language("tr_TR"), "tr")
        self.assertEqual(i18n.detect_system_language("de-DE"), "de")
        self.assertEqual(i18n.detect_system_language("zh_CN"), "zh")
        self.assertEqual(i18n.detect_system_language("ar_SA"), "ar")
        self.assertEqual(i18n.detect_system_language("fi_FI"), "fi")
        self.assertEqual(i18n.detect_system_language("pt_BR"), "pt")
        self.assertEqual(i18n.detect_system_language("xx_YY"), "en")
        self.assertEqual(i18n.detect_system_language(""), "en")
        self.assertTrue(i18n.is_rtl("ar"))
        self.assertFalse(i18n.is_rtl("en"))
        self.assertFalse(i18n.is_rtl("tr"))

    def test_translation_formatting_all_languages(self):
        for code, _, _ in i18n.LANGUAGES:
            i18n.set_language(code)
            self.assertIn("3", i18n.tr("macros_to_explode", n=3))
            self.assertIn("65", i18n.tr("pct_fmt", pct=65))
            self.assertIn("100", i18n.tr("log_scan_result", parts=100, bolts=20, macros=5))
            self.assertIn("boom", i18n.tr("msg_conv_failed", err="boom"))
        i18n.set_language("en")


if __name__ == "__main__":
    unittest.main()
