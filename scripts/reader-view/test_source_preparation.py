#!/usr/bin/env python3
"""Tests for safe extraction of native Reading View source filenames."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "prepare-readingview-sources.py"
SPEC = importlib.util.spec_from_file_location("prepare_readingview_sources", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class SourceFilenameTests(unittest.TestCase):
    def test_decodes_zip_internal_path_before_selecting_basename(self):
        source = (
            "https://archive.org/download/CineFex_1990/"
            "CineFex%201990%20No%2041.zip/"
            "CineFex%201990%20No%2041%2F1.ReadingView.html"
        )
        self.assertEqual(MODULE.source_filename(source), "1.ReadingView.html")

    def test_accepts_plain_declared_html_source(self):
        self.assertEqual(
            MODULE.source_filename("https://example.org/archive/2.ReadingView.html"),
            "2.ReadingView.html",
        )

    def test_rejects_non_https_sources(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            MODULE.source_filename("http://example.org/1.ReadingView.html")

    def test_rejects_encoded_backslash_in_filename(self):
        with self.assertRaisesRegex(ValueError, "filename"):
            MODULE.source_filename("https://example.org/archive/unsafe%5Cname.html")


if __name__ == "__main__":
    unittest.main()
