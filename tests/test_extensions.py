"""Tests for the optional extensions (stdlib only, no network, no ffmpeg, no Whisper).

Run: py -m unittest tests.test_extensions
"""
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "extensions"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


transcribe = load("ext_transcribe", EXT / "audio" / "transcribe.py")
clean_audio = load("ext_clean_audio", EXT / "audio" / "clean_audio.py")
tts = load("ext_tts_trailer", EXT / "tts" / "tts_trailer.py")


def run(func, argv, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = func(argv, **kw)
        except SystemExit as e:  # argparse
            code = e.code
    return code, out.getvalue(), err.getvalue()


NO_ENGINES = {"faster-whisper": False, "openai-whisper": False, "cli": False}

TRAILER = """# Trailer

## Episode trailer (45 s)
| Time | Audio | Notes |
|---|---|---|
| 0:00–0:04 | [CLIP: episode, COLD OPEN] Host: «The real line from the script.» | cold |
| 0:04–0:06 | [MUSIC: theme sting] | |
| 0:40–0:45 | (new VO) Host: «New episode out Tuesday, wherever you listen.» | CTA |

## Teaser (12 s)
| Time | Audio | Notes |
|---|---|---|
| 0:00–0:05 | (new VO) میزبان: «چرا همه چیز از یک فنجان شروع شد؟» | |
"""


class HelpTests(unittest.TestCase):
    def test_help_runs_for_every_script(self):
        for script in ("audio/transcribe.py", "audio/clean_audio.py", "tts/tts_trailer.py"):
            proc = subprocess.run([sys.executable, str(EXT / script), "--help"],
                                  capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(proc.returncode, 0, script)
            self.assertIn("usage", proc.stdout.lower(), script)


class TranscribeTests(unittest.TestCase):
    def test_check_without_engines_prints_install_hint(self):
        with mock.patch.object(transcribe, "detect", return_value=NO_ENGINES):
            code, out, err = run(transcribe.main, ["--check"])
        self.assertEqual(code, 1)
        self.assertIn("pip install", err)

    def test_dry_run_without_engines(self):
        with mock.patch.object(transcribe, "detect", return_value=NO_ENGINES):
            code, out, err = run(transcribe.main, ["ep.mp3", "--language", "fa", "--dry-run", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertTrue(data["outputs"][0].endswith("ep.srt"))
        self.assertTrue(data["outputs"][1].endswith("ep.txt"))

    def test_missing_engine_returns_1_and_never_installs(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "ep.wav"
            f.write_bytes(b"RIFF")
            with mock.patch.object(transcribe, "detect", return_value=NO_ENGINES), \
                    mock.patch.object(transcribe.subprocess, "run") as sp:
                code, out, err = run(transcribe.main, [str(f)])
            sp.assert_not_called()
        self.assertEqual(code, 1)

    def test_cli_engine_dry_run_shows_command(self):
        engines = dict(NO_ENGINES, cli=True)
        with mock.patch.object(transcribe, "detect", return_value=engines):
            code, out, err = run(transcribe.main, ["ep.mp3", "--language", "en", "--dry-run", "--json"])
        self.assertIn("--language en", json.loads(out)["command"])

    def test_srt_format(self):
        srt = transcribe.to_srt([(0.0, 1.5, " Hello"), (61.25, 3725.0, "سلام")])
        self.assertIn("1\n00:00:00,000 --> 00:00:01,500\nHello", srt)
        self.assertIn("00:01:01,250 --> 01:02:05,000", srt)
        self.assertEqual(transcribe.to_txt([(0, 1, " a "), (1, 2, "b")]), "a\nb\n")

    def test_no_file_is_usage_error(self):
        code, out, err = run(transcribe.main, [])
        self.assertEqual(code, 2)


class CleanAudioTests(unittest.TestCase):
    def test_dry_run_podcast_target(self):
        code, out, err = run(clean_audio.main, ["ep.wav", "--dry-run", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        cmd = " ".join(data["command"])
        self.assertIn("loudnorm=I=-16.0", cmd)
        self.assertIn("areverse", cmd)
        self.assertTrue(data["output"].endswith("ep_clean.wav"))
        self.assertIn("-n", data["command"])  # never overwrite without --overwrite

    def test_dry_run_video_target_and_pauses(self):
        code, out, err = run(clean_audio.main, ["clip.mp3", "--target", "video", "--shorten-pauses", "1.5", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("loudnorm=I=-14.0", out)
        self.assertIn("stop_duration=1.5", out)
        self.assertIn("clip_clean.mp3", out)

    def test_measure_only_dry_run(self):
        code, out, err = run(clean_audio.main, ["clip.mp4", "--measure-only", "--target", "video", "--dry-run"])
        self.assertIn("print_format=json", out)
        self.assertIn("-f null", out)

    def test_missing_ffmpeg_returns_1(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "ep.wav"
            f.write_bytes(b"RIFF")
            with mock.patch.object(clean_audio.shutil, "which", return_value=None):
                code, out, err = run(clean_audio.main, [str(f)])
        self.assertEqual(code, 1)
        self.assertIn("ffmpeg", err)

    def test_refuses_to_overwrite_original(self):
        code, out, err = run(clean_audio.main, ["ep.wav", "--out", "ep.wav", "--dry-run"])
        self.assertEqual(code, 2)

    def test_bad_pause_values(self):
        code, out, err = run(clean_audio.main, ["ep.wav", "--shorten-pauses", "0.5", "--keep-pause", "0.6"])
        self.assertEqual(code, 2)

    def test_parse_measurement(self):
        stderr = 'noise\n{\n\t"input_i" : "-19.52",\n\t"input_tp" : "-3.10",\n\t"input_lra" : "6.40"\n}\n'
        self.assertEqual(clean_audio.parse_measure(stderr)["input_i"], "-19.52")


class TtsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.trailer = Path(self.tmp.name) / "06-trailer.md"
        self.trailer.write_text(TRAILER, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_parse_new_vo_only(self):
        cues = tts.parse_trailer(TRAILER)
        self.assertEqual([c["text"] for c in cues],
                         ["New episode out Tuesday, wherever you listen.", "چرا همه چیز از یک فنجان شروع شد؟"])
        self.assertEqual(cues[0]["speaker"], "Host")
        self.assertEqual(cues[1]["speaker"], "میزبان")

    def test_parse_whole_and_section(self):
        self.assertEqual(len(tts.parse_trailer(TRAILER, whole=True)), 3)
        teaser = tts.parse_trailer(TRAILER, section="Teaser")
        self.assertEqual(len(teaser), 1)

    def test_dry_run_never_shows_key_or_sends(self):
        env = {"OPENAI_API_KEY": "sk-secret-test-value-123"}
        with mock.patch.object(tts.urllib.request, "urlopen") as net:
            code, out, err = run(tts.main, [str(self.trailer), "--dry-run", "--json"], env=env)
        net.assert_not_called()
        self.assertEqual(code, 0)
        self.assertNotIn("sk-secret-test-value-123", out + err)
        data = json.loads(out)
        self.assertEqual(data["provider"], "openai")
        self.assertEqual(data["requests"][0]["url"], "https://api.openai.com/v1/audio/speech")
        self.assertEqual(data["requests"][0]["body"]["input"], "New episode out Tuesday, wherever you listen.")

    def test_elevenlabs_selected_by_env(self):
        env = {"ELEVENLABS_API_KEY": "el-secret", "ELEVENLABS_VOICE_ID": "voice123"}
        code, out, err = run(tts.main, [str(self.trailer), "--dry-run", "--json"], env=env)
        data = json.loads(out)
        self.assertEqual(data["provider"], "elevenlabs")
        self.assertIn("/v1/text-to-speech/voice123", data["requests"][0]["url"])
        self.assertNotIn("el-secret", out + err)

    def test_without_yes_nothing_is_sent(self):
        env = {"OPENAI_API_KEY": "sk-x"}
        with mock.patch.object(tts.urllib.request, "urlopen") as net:
            code, out, err = run(tts.main, [str(self.trailer)], env=env)
        net.assert_not_called()
        self.assertEqual(code, 1)
        self.assertIn("--yes", err)

    def test_no_key_with_yes_fails_cleanly(self):
        code, out, err = run(tts.main, [str(self.trailer), "--yes"], env={})
        self.assertEqual(code, 1)
        self.assertIn("OPENAI_API_KEY", err)

    def test_yes_sends_with_auth_and_writes_cue_sheet(self):
        env = {"OPENAI_API_KEY": "sk-x"}
        fake = mock.MagicMock()
        fake.__enter__.return_value.read.return_value = b"ID3fake"
        with mock.patch.object(tts.urllib.request, "urlopen", return_value=fake) as net:
            code, out, err = run(tts.main, [str(self.trailer), "--yes"], env=env)
        self.assertEqual(code, 0)
        self.assertEqual(net.call_count, 2)
        req = net.call_args_list[0][0][0]
        self.assertEqual(req.get_header("Authorization"), "Bearer sk-x")
        self.assertNotIn("sk-x", out + err)
        cues = (self.trailer.parent / "tts" / "cues.md").read_text(encoding="utf-8")
        self.assertIn("AI voice", cues)

    def test_nothing_to_voice(self):
        self.trailer.write_text("## Trailer\nno table\n", encoding="utf-8")
        code, out, err = run(tts.main, [str(self.trailer), "--dry-run"], env={})
        self.assertEqual(code, 1)


class VideoPlanSchemaTests(unittest.TestCase):
    def test_schema_parses_and_has_required_fields(self):
        path = ROOT / "skills" / "podcast-video" / "references" / "video-plan.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("videos", schema["required"])
        video = schema["$defs"]["video"]
        for field in ("id", "type", "aspect", "duration_s", "audio", "captions", "on_screen_text"):
            self.assertIn(field, video["required"])
        self.assertIn("9:16", video["properties"]["aspect"]["enum"])

    def test_schema_example_has_required_fields(self):
        path = ROOT / "skills" / "podcast-video" / "references" / "video-plan.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        example = schema["examples"][0]
        for key in schema["required"]:
            self.assertIn(key, example)
        for v in example["videos"]:
            for key in schema["$defs"]["video"]["required"]:
                self.assertIn(key, v)


if __name__ == "__main__":
    unittest.main()
