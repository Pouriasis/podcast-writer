import shutil
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "skills" / "podcast-writer" / "scripts"))
import fa_text  # noqa: E402

ZWNJ = chr(0x200C)


def kinds(text):
    return [(f["kind"], f["found"], f["suggestion"]) for f in fa_text.check_text(text)]


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*a)


class FaTextTest(unittest.TestCase):
    def test_arabic_letters(self):
        found = kinds("كتاب علي")
        self.assertIn(("arabic-char", "ك", "ک"), found)
        self.assertIn(("arabic-char", "ي", "ی"), found)

    def test_mi_prefix_detached_and_attached(self):
        self.assertIn(("zwnj-prefix", "می خوام", "می" + ZWNJ + "خوام"), kinds("من می خوام برم"))
        self.assertIn(("zwnj-prefix", "نمیدونم", "نمی" + ZWNJ + "دونم"), kinds("نمیدونم چرا"))
        self.assertIn(("zwnj-prefix", "میشه", "می" + ZWNJ + "شه"), kinds("میشه؟"))

    def test_mi_exceptions_are_left_alone(self):
        self.assertEqual(kinds("میز و میوه و میدان و میلیون و میمون"), [])
        self.assertEqual(kinds("می" + ZWNJ + "خوام بیام"), [])

    def test_suffixes(self):
        self.assertIn(("zwnj-suffix", "کتاب ها", "کتاب" + ZWNJ + "ها"), kinds("این کتاب ها"))
        self.assertIn(("zwnj-suffix", "بزرگ ترین", "بزرگ" + ZWNJ + "ترین"), kinds("بزرگ ترین شهر"))
        self.assertIn(("zwnj-suffix", "خانه ای", "خانه" + ZWNJ + "ای"), kinds("یه خانه ای بود"))
        # conservative: «تر» alone (wet) and accepted joined forms are not touched
        self.assertEqual(kinds("لباس تر شد"), [])
        self.assertEqual(kinds("بیشتر و کمتر و دختر و دفتر"), [])
        self.assertEqual(kinds("که ای"), [])

    def test_digits_in_persian_prose(self):
        self.assertIn(("latin-digits", "1350", "۱۳۵۰"), kinds("در سال 1350 بود"))

    def test_digit_exceptions(self):
        for line in ["زمان ~6:13 (7:35) است", "شروع از 0:00 و 01:02:03", "لینک https://a.com/b2 است",
                     "هشتگ #نان_2 است", "[MUSIC: theme 2] حالا", "کد `x 5` است", "یادداشت <!-- F3 --> است",
                     "فایل 03-script.md است", "the segment 5 of the show است"]:
            self.assertEqual([k for k in kinds(line) if k[0] == "latin-digits"], [], line)

    def test_fenced_code_skipped_but_text_fence_checked(self):
        md = "```json\n{\"a\": \"سال 12\"}\n```\n```text\nپست سال 1400\n```\n"
        found = fa_text.check_text(md)
        self.assertEqual([f["found"] for f in found], ["1400"])
        self.assertEqual(found[0]["line"], 5)

    def test_frontmatter_skipped(self):
        self.assertEqual(fa_text.check_text("---\nonboarding: complete\ndate: 2026-01-01\n---\nسلام\n"), [])

    def test_line_and_col(self):
        f = fa_text.check_text("سطر اول\nسال 1350\n")[0]
        self.assertEqual((f["line"], f["col"]), (2, 5))

    def test_fixtures(self):
        self.assertEqual(fa_text.check_file(FIX / "fa_clean.md"), [])
        found = fa_text.check_file(FIX / "fa_sample.md")
        self.assertEqual(len(found), 12)
        self.assertEqual({f["kind"] for f in found}, {"zwnj-prefix", "zwnj-suffix", "latin-digits", "arabic-char"})

    def test_fix_write_is_idempotent(self):
        d = tempfile.mkdtemp()
        try:
            p = Path(d) / "x.md"
            shutil.copy(FIX / "fa_sample.md", p)
            self.assertEqual(quiet(fa_text.main, ["fix", str(p)]), 1)          # dry run reports
            self.assertEqual(fa_text.check_file(p) != [], True)          # and changes nothing
            self.assertEqual(quiet(fa_text.main, ["fix", str(p), "--write"]), 0)
            self.assertEqual(fa_text.check_file(p), [])
            text = p.read_text(encoding="utf-8")
            self.assertIn("می" + ZWNJ + "خوایم", text)
            self.assertIn("~2:10 (2:10)", text)
            self.assertIn("https://example.com/page2", text)
            self.assertEqual(quiet(fa_text.main, ["check", str(p)]), 0)
        finally:
            shutil.rmtree(d)

    def test_usage_error(self):
        self.assertEqual(quiet(fa_text.main, ["check", "does-not-exist.md"]), 2)


if __name__ == "__main__":
    unittest.main()
