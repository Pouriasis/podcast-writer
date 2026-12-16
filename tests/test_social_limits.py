import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "skills" / "podcast-writer" / "scripts"))
import social_limits as sl  # noqa: E402


def block(heading, body, label=None):
    lab = f"**{label}**\n" if label else ""
    return f"## Posts\n\n### {heading}\n\n{lab}```text\n{body}\n```\n"


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*a)


class SocialLimitsTest(unittest.TestCase):
    def test_platform_detection(self):
        self.assertEqual(sl.platforms_in("X"), ["x"])
        self.assertEqual(sl.platforms_in("Thread on X"), ["x"])
        self.assertEqual(sl.platforms_in("اینستاگرام"), ["instagram"])
        self.assertEqual(sl.platforms_in("تلگرام"), ["telegram"])
        self.assertEqual(sl.platforms_in("لینکدین"), ["linkedin"])
        self.assertEqual(sl.platforms_in("Shorts title:"), ["youtube-shorts-title"])
        self.assertEqual(sl.platforms_in("YouTube community post"), ["youtube-community"])
        self.assertEqual(sl.platforms_in("Instagram carousel (7 slides)"), ["carousel"])
        self.assertEqual(sl.platforms_in("Instagram (carousel caption)"), ["instagram"])
        self.assertEqual(sl.platforms_in("کپشن پست (اینستاگرام / تیک" + chr(0x200C) + "تاک)"),
                         ["instagram", "tiktok"])
        self.assertEqual(sl.platforms_in("Instagram stories"), [])
        self.assertIsNone(sl.platforms_in("Clip 1"))
        self.assertIsNone(sl.platforms_in("Xylophone notes"))

    def test_x_weighting_and_limit(self):
        ok = sl.check_text(block("X", "a" * 257 + " [LINK]"))[0]   # 258 + 23 = 281
        self.assertEqual(ok["count"], 281)
        self.assertTrue(ok["over"])
        fine = sl.check_text(block("X", "a" * 250))[0]
        self.assertFalse(fine["over"])

    def test_instagram_warnings_do_not_fail(self):
        r = sl.check_text(block("Instagram", "b" * 130 + "\n[LINK] #a #b #c #d #e #f #g #h #i"))[0]
        self.assertFalse(r["over"])
        self.assertEqual(len(r["warnings"]), 3)

    def test_label_beats_heading(self):
        r = sl.check_text(block("Clip 1", "Title", label="Shorts title:"))[0]
        self.assertEqual(r["platform"], "youtube-shorts-title")

    def test_fixture(self):
        results = sl.check_file(FIX / "social_sample.md")
        over = [r for r in results if r.get("over")]
        self.assertEqual(len(over), 1)
        self.assertEqual(over[0]["platform"], "x")
        plats = [r["platform"] for r in results]
        self.assertIn("telegram", plats)
        self.assertIn("linkedin", plats)
        self.assertIn(None, plats)  # stories are skipped
        self.assertEqual(quiet(sl.main, [str(FIX / "social_sample.md")]), 1)

    def test_exit_zero_when_within_limits(self):
        import tempfile
        import os
        fd, p = tempfile.mkstemp(suffix=".md")
        os.close(fd)
        try:
            Path(p).write_text(block("LinkedIn", "short post"), encoding="utf-8")
            self.assertEqual(quiet(sl.main, [p]), 0)
        finally:
            os.remove(p)


if __name__ == "__main__":
    unittest.main()
