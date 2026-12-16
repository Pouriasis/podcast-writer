import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "skills" / "podcast-writer" / "scripts"))
import textstats as ts  # noqa: E402

ZWNJ = chr(0x200C)


class TextstatsTest(unittest.TestCase):
    def test_words_skip_cues_and_join_zwnj(self):
        self.assertEqual(len(ts.words("we go (beat) now [SFX: door]")), 3)
        self.assertEqual(len(ts.words("می" + ZWNJ + "خوایم بریم")), 2)

    def test_x_weight(self):
        self.assertEqual(ts.x_weight("abc"), 3)
        self.assertEqual(ts.x_weight("hi [LINK]"), 3 + 23)
        self.assertEqual(ts.x_weight("https://example.com/x"), 23)
        self.assertEqual(ts.x_weight(chr(0x1F600)), 2)
        self.assertEqual(ts.x_weight("سلام"), 4)

    def test_mmss(self):
        self.assertEqual(ts.mmss(75), "1:15")
        self.assertEqual(ts.mmss(5), "0:05")

    def test_runtime_counts_spoken_words_only(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ts.runtime(FIX / "script_en.md", None, 60, ["Writer's notes"])
        out = buf.getvalue()
        self.assertIn("spoken words: 49", out)
        self.assertIn("at 140 wpm", out)
        self.assertIn("SEGMENT 1: Ovens", out)


if __name__ == "__main__":
    unittest.main()
