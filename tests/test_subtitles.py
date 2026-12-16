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
import subtitles as st  # noqa: E402

ZWNJ = chr(0x200C)


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = st.main(list(args))
    return code, out.getvalue(), err.getvalue()


class SubtitlesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_times(self):
        self.assertEqual(st.parse_time("01:02:03,500"), 3723.5)
        self.assertEqual(st.parse_time("02:03.250"), 123.25)
        self.assertEqual(st.parse_time("۱:۰۵"), 65)
        self.assertEqual(st.hms(3723.9), "01:02:03")
        self.assertEqual(st.yt(65), "1:05")
        self.assertEqual(st.yt(3725), "1:02:05")

    def test_normalize_srt_bom_crlf_speakers(self):
        md, turns = st.normalize(FIX / "sample.srt")
        self.assertNotIn("﻿", md)
        self.assertNotIn("\r", md)
        self.assertEqual([t["speaker"] for t in turns], ["Host", "Guest", "Host"])
        self.assertIn("[00:00:00] Host: Welcome to the demo show. Today we talk about bread and ovens.", md)
        self.assertIn("[00:00:09] Guest: Thanks for having me.", md)
        self.assertIn("[00:00:40] Host: That was a long pause.", md)
        self.assertIn("<!-- end 00:00:45 -->", md)

    def test_normalize_gap_splits_same_speaker(self):
        srt = "1\n00:00:01,000 --> 00:00:02,000\nA: one\n\n2\n00:00:20,000 --> 00:00:21,000\ntwo\n"
        p = self.tmp / "g.srt"
        p.write_text(srt, encoding="utf-8")
        _, turns = st.normalize(p)
        self.assertEqual(len(turns), 2)
        self.assertEqual(turns[1]["speaker"], "A")

    def test_normalize_vtt_and_txt(self):
        _, turns = st.normalize(FIX / "sample.vtt")
        self.assertEqual([(t["speaker"], st.hms(t["start"])) for t in turns],
                         [("Ana", "00:00:01"), ("Ben", "00:00:06")])
        self.assertEqual(turns[0]["text"], "Hello and welcome. This is a test.")
        _, turns = st.normalize(FIX / "sample.txt")
        self.assertEqual([t["speaker"] for t in turns], ["Ana", "Ben", "Ana"])
        self.assertEqual(turns[0]["text"], "First line of the talk that continues here.")
        self.assertEqual(turns[1]["start"], 62)

    def test_normalize_cli_writes_file(self):
        out = self.tmp / "transcript.md"
        code, msg, _ = run("normalize", str(FIX / "sample.srt"), "--out", str(out))
        self.assertEqual(code, 0)
        self.assertTrue(out.read_text(encoding="utf-8").startswith("# Transcript"))

    def test_find_in_srt_exact_cue(self):
        code, out, _ = run("find", str(FIX / "sample.srt"), "--quote", "today we talk about BREAD", "--json")
        data = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(data["precision"], "cue")
        self.assertEqual(data["start_seconds"], 4.2)

    def test_find_is_zwnj_and_space_tolerant(self):
        segs, _ = st.load_transcript_segments(FIX / "sample.srt")
        hit = st.find(segs, "میخوام درباره ی نان")      # no half-spaces in the query
        self.assertIsNotNone(hit)
        self.assertEqual(hit["cue_start"], 14.1)
        hit = st.find(segs, "مي" + ZWNJ + "خوام")       # Arabic ya
        self.assertIsNotNone(hit)

    def test_find_fuzzy_and_not_found(self):
        segs, _ = st.load_transcript_segments(FIX / "sample.srt")
        self.assertIsNotNone(st.find(segs, "Thanks for havin me"))
        code, out, _ = run("find", str(FIX / "sample.srt"), "--quote", "completely unrelated sentence here")
        self.assertEqual(code, 1)
        self.assertIn("not found", out)

    def test_find_in_normalized_transcript_is_estimated(self):
        out = self.tmp / "t.md"
        run("normalize", str(FIX / "sample.srt"), "--out", str(out))
        code, txt, _ = run("find", str(out), "--quote", "That was a long pause", "--json")
        data = json.loads(txt)
        self.assertEqual(data["precision"], "estimated")
        self.assertEqual(data["start"], "00:00:40")

    def test_chapters_valid(self):
        code, out, _ = run("chapters", "--at", "0:00=Intro", "--at", "1:30=Ovens", "--at", "۱۰:۰۵=Outro")
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["0:00 Intro", "1:30 Ovens", "10:05 Outro"])

    def test_chapters_invalid(self):
        chapters, errors = st.build_chapters(["0:05=A", "0:10=B"])
        text = " ".join(errors)
        self.assertIn("0:00", text)
        self.assertIn("at least 3", text)
        self.assertIn("shorter than 10 s", text)
        _, errors = st.build_chapters(["0:00=A", "2:00=B", "1:00=C"])
        self.assertTrue(any("out of order" in e for e in errors))

    def test_chapters_against_transcript_end(self):
        code, _, err = run("chapters", str(FIX / "sample.srt"), "--at", "0:00=A", "--at", "0:15=B",
                           "--at", "0:40=C")
        self.assertEqual(code, 1)
        self.assertIn("last chapter", err)


if __name__ == "__main__":
    unittest.main()
