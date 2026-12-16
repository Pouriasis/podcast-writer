import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "skills" / "podcast-writer" / "scripts"))
import benchmarks as bm  # noqa: E402


def script(n_words, segments=3):
    body = ["# Demo", ""]
    per = max(1, n_words // segments)
    for s in range(segments):
        body += [f"[SEGMENT {s + 1}: part]", "", "HOST: " + " ".join(["word"] * per), ""]
    return "\n".join(body)


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = bm.main(list(args))
    return code, out.getvalue()


class BenchmarksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for name, words in (("e1", 1400), ("e2", 1400), ("e3", 1500)):
            d = self.tmp / "episodes" / name
            d.mkdir(parents=True)
            (d / "03-script.md").write_text(script(words), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_script_stats_match_textstats(self):
        st = bm.script_stats(FIX / "script_en.md")
        self.assertEqual(st["words"], 49)
        self.assertEqual(st["segments"], 4)
        self.assertEqual(st["wpm"], 140)

    def test_table_and_median(self):
        code, out = run(str(self.tmp), "--json")
        data = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([e["episode"] for e in data["episodes"]], ["e1", "e2", "e3"])
        self.assertEqual(data["median"]["words"], 1398)  # 3 x 466

    def test_show_profile_wpm(self):
        (self.tmp / "show-profile").mkdir()
        (self.tmp / "show-profile" / "voice.md").write_text("Pace: about 150 wpm\n", encoding="utf-8")
        rows = bm.collect(self.tmp)
        self.assertEqual(rows[0]["wpm"], 150)

    def test_compare_flags_deviation(self):
        new = self.tmp / "episodes" / "e4" / "03-script.md"
        new.parent.mkdir()
        new.write_text(script(2400), encoding="utf-8")
        code, out = run("compare", str(new), "--json")
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual({f["metric"] for f in data["flags"]}, {"words", "minutes"})
        new.write_text(script(1500), encoding="utf-8")
        code, _ = run("compare", str(new))
        self.assertEqual(code, 0)

    def test_compare_uses_bible_when_few_episodes(self):
        solo = Path(tempfile.mkdtemp())
        try:
            (solo / "episodes" / "a").mkdir(parents=True)
            s = solo / "episodes" / "a" / "03-script.md"
            s.write_text(script(600), encoding="utf-8")
            code, out = run("compare", str(s))
            self.assertEqual(code, 0)
            self.assertIn("not enough episodes", out)
            (solo / "show-bible.md").write_text(
                "# Bible\n\n## Benchmarks\n- Typical runtime: 10 min\n- Spoken words: 1,200\n- Segments: 3\n\n## Other\n",
                encoding="utf-8")
            code, out = run("compare", str(s), "--json")
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(out)["source"], "Show Bible benchmarks")
        finally:
            shutil.rmtree(solo)


if __name__ == "__main__":
    unittest.main()
