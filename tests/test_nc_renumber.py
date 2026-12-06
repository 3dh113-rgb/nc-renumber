#!/usr/bin/env python3
"""Tests for nc_renumber."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nc_renumber import main, renumber_text


SAMPLE = """(synthetic)
O1
N5 G0 X0
G1 X10
; comment only line
G1 Y10
M30
"""


class TestRenumber(unittest.TestCase):
    def test_basic(self):
        out = renumber_text(SAMPLE, start=10, increment=10)
        lines = out.splitlines()
        # comment-only and blank-ish kept; code lines get N10, N20, ...
        code_ns = [ln for ln in lines if ln.lstrip().upper().startswith("N")]
        self.assertTrue(any(ln.lstrip().startswith("N10") for ln in lines))
        self.assertIn("N10", "\n".join(lines))

    def test_strip_comments(self):
        out = renumber_text(SAMPLE, strip_comments=True)
        self.assertNotIn("(", out)
        self.assertNotIn(";", out)

    def test_bad_increment(self):
        with self.assertRaises(ValueError):
            renumber_text(SAMPLE, increment=0)

    def test_cli(self):
        root = Path(__file__).resolve().parents[1]
        demo = root / "examples" / "synthetic_demo.nc"
        with tempfile.NamedTemporaryFile("w", suffix=".nc", delete=False) as f:
            out_path = f.name
        try:
            self.assertEqual(main([str(demo), "-o", out_path, "--start", "100"]), 0)
            text = Path(out_path).read_text(encoding="utf-8")
            self.assertIn("N100", text)
        finally:
            os.unlink(out_path)


if __name__ == "__main__":
    unittest.main()
