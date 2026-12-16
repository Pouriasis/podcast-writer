"""Tests for skills/podcast-writer/scripts/build_page.py (standard library only).

Run from the repository root:  python -m unittest tests.test_build_page
"""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "podcast-writer" / "scripts"
FIX = Path(__file__).resolve().parent / "fixtures" / "page"
sys.path.insert(0, str(SCRIPTS))

import build_page as bp  # noqa: E402


def build(folder, **kw):
    out = Path(tempfile.mkdtemp()) / "episode.html"
    r = bp.build(folder, out, **kw)
    return None if r is None else r[0]


class Copy:
    """A temporary copy of a fixture folder, optionally with only some files."""

    def __init__(self, name, keep=None):
        self.dir = Path(tempfile.mkdtemp())
        self.ep = self.dir / name
        shutil.copytree(FIX / name, self.ep)
        if keep is not None:
            for p in self.ep.iterdir():
                if p.is_file() and p.name not in keep:
                    p.unlink()

    def __enter__(self):
        return self.ep

    def __exit__(self, *a):
        shutil.rmtree(self.dir, ignore_errors=True)


class PersianSolo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = build(FIX / "fa-solo")

    def test_rtl_and_language(self):
        self.assertIn('<html lang="fa" dir="rtl">', self.html)
        self.assertIn("fonts.googleapis.com", self.html)
        self.assertIn("Vazirmatn", self.html)

    def test_escapes_input(self):
        self.assertNotIn("<script>alert(1)</script>", self.html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", self.html)

    def test_hidden_tags_and_writer_notes_removed(self):
        self.assertNotIn("<!-- F1 -->", self.html)
        self.assertNotIn("F1 --", self.html)
        self.assertNotIn("WRITERSNOTE", self.html)

    def test_persian_digits_in_generated_numbers(self):
        # four facts in the hero figures, written with Persian digits
        self.assertRegex(self.html, r'<div class="fig"><b>۴</b>')
        self.assertNotRegex(self.html, r'<div class="fig"><b>4</b>')

    def test_research_charts(self):
        self.assertIn('id="timeline"', self.html)
        years = re.findall(r'<span class="yr">([^<]+)</span>', self.html)
        self.assertEqual(years, ["۱۶۲۰", "۱۸۵۰", "۲۰۲۳"])  # Solar Hijri ۱۴۰۲ is skipped for its Gregorian year
        self.assertIn('id="factTable"', self.html)
        self.assertIn('class="sbar"', self.html)
        self.assertIn("<details class=\"data\">", self.html)

    def test_outline_run_of_show(self):
        widths = re.findall(r'<div style="flex:([0-9.]+);background:var\(--c\d\)" data-tip', self.html)
        self.assertEqual([round(float(w), 2) for w in widths[:3]], [0.5, 6.0, 3.5])
        self.assertIn("gate ok", self.html)  # 03 exists, so Gate B is past

    def test_script_reader(self):
        self.assertIn('class="who"', self.html)
        self.assertIn("<mark>[VERIFY: سال ۱۸۵۰]</mark>", self.html)
        self.assertIn("<mark>[TODO: نام محله]</mark>", self.html)
        self.assertIn('<div class="cue">[MUSIC: theme in]</div>', self.html)
        self.assertNotIn("یادداشت کاری برای تیم", self.html)

    def test_edit_verdict_and_progress(self):
        self.assertIn("NEEDS REVISION", self.html)
        self.assertIn('class="st warn"', self.html)
        self.assertIn('class="st next"', self.html)  # 06-trailer is missing

    def test_release_and_social(self):
        self.assertIn('class="cp"', self.html)
        self.assertIn("پیشنهادی", self.html)
        self.assertIn("<h1>تاریخ نان در شهر</h1>", self.html)  # the recommended title is the hero title
        text = "صف نان، میدان کوچک محله. چرا؟ [LINK]"
        n = bp.ts.x_weight(text)
        self.assertIn(f"{bp.Ctx('fa').num(n)}/۲۸۰", self.html)
        self.assertIn('id="schedule"', self.html)
        self.assertIn('class="days"', self.html)


class EnglishInterview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = build(FIX / "en-interview")

    def test_ltr_and_bible(self):
        self.assertIn('<html lang="en" dir="ltr">', self.html)
        self.assertIn("Demo Workshop Talks", self.html)
        self.assertIn("#faf7f2", self.html.lower())  # background from the bible's Visual identity

    def test_speakers_and_cues(self):
        self.assertIn(">HOST:</b>", self.html)
        self.assertIn(">GUEST:</b>", self.html)
        self.assertIn('<span class="dc">(laughs)</span>', self.html)
        self.assertIn("[CLIP: best guest line — choose in edit]", self.html)

    def test_escaping_of_markup_in_facts(self):
        self.assertIn("&lt;b&gt;bold&lt;/b&gt; &amp; ampersand", self.html)

    def test_titles_runtime_and_extras(self):
        self.assertIn("<h1>A Workshop in a Closet</h1>", self.html)
        self.assertIn('id="runtime"', self.html)
        self.assertIn('id="blog"', self.html)
        self.assertIn("READY", self.html)
        self.assertNotIn('id="timeline"', self.html)  # fewer than three dated facts

    def test_exports_card(self):
        with Copy("en-interview") as ep:
            (ep / "exports").mkdir()
            (ep / "exports" / "script.docx").write_bytes(b"PK")
            (ep / "exports" / "script.pdf").write_bytes(b"%PDF")
            out = ep / "episode.html"
            doc, _ = bp.build(ep, out)
            self.assertIn('href="exports/script.docx"', doc)
            self.assertIn('href="exports/script.pdf"', doc)


class Robustness(unittest.TestCase):
    def test_gate_b_awaiting(self):
        with Copy("fa-solo", keep={"00-brief.md", "01-research.md", "02-outline.md"}) as ep:
            html = build(ep)
            self.assertIn('class="st wait"', html)
            self.assertIn("در انتظار تأیید", html)
            self.assertNotIn('id="script"', html)

    def test_any_single_file(self):
        names = [p.name for p in (FIX / "fa-solo").iterdir()]
        for n in names:
            with self.subTest(file=n), Copy("fa-solo", keep={n}) as ep:
                self.assertIsNotNone(build(ep))

    def test_odd_files_never_crash(self):
        with Copy("en-interview", keep=set()) as ep:
            (ep / "01-research.md").write_text("# x\n\n## Key facts\n\n| a |\n|\n| | | |\n", encoding="utf-8")
            (ep / "02-outline.md").write_text("| Time |\n|---|\n| nonsense |\n```\nunclosed", encoding="utf-8")
            (ep / "03-script.md").write_text("[", encoding="utf-8")
            (ep / "07-social.md").write_text("## X\n```\n" + "a" * 400 + "\n```\n", encoding="utf-8")
            (ep / "08-video-plan.json").write_text("{not json", encoding="utf-8")
            html = build(ep, lang="en")
            self.assertIsNotNone(html)
            self.assertIn("<pre class=\"code\">{not json</pre>", html)
            self.assertIn('class="f over"', html)  # 400 characters over X's 280

    def test_empty_folder(self):
        with Copy("en-interview", keep=set()) as ep:
            self.assertIsNone(build(ep))

    def test_cli(self):
        script = str(SCRIPTS / "build_page.py")
        r = subprocess.run([sys.executable, script, "--help"], capture_output=True)
        self.assertEqual(r.returncode, 0)
        r = subprocess.run([sys.executable, script, str(FIX / "missing-folder")], capture_output=True)
        self.assertEqual(r.returncode, 2)
        with Copy("fa-solo") as ep:
            out = ep.parent / "page.html"
            r = subprocess.run([sys.executable, script, str(ep), "--out", str(out), "--lang", "fa"], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(out.is_file())
            self.assertFalse((ep / "episode.html").exists())


if __name__ == "__main__":
    unittest.main()
