import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "hooks" / "scripts" / "gate.py"
LINT = ROOT / "hooks" / "scripts" / "lint.py"
FIX = Path(__file__).resolve().parent / "fixtures"


def run_hook(script, payload, raw=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("CLAUDE_PLUGIN_ROOT", None)
    p = subprocess.run([sys.executable, str(script)], input=(raw if raw is not None else json.dumps(payload)).encode("utf-8"),
                       capture_output=True, env=env, timeout=60)
    out = p.stdout.decode("utf-8").strip()
    return p.returncode, (json.loads(out) if out else None)


def payload(cwd, path, tool="Write"):
    return {"tool_name": tool, "tool_input": {"file_path": str(path), "content": "x"}, "cwd": str(cwd),
            "hook_event_name": "PreToolUse"}


class GateTest(unittest.TestCase):
    def setUp(self):
        self.proj = Path(tempfile.mkdtemp())
        (self.proj / "episodes" / "e1").mkdir(parents=True)
        (self.proj / "seasons" / "s1").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.proj)

    def bible(self, status, where=None):
        (where or self.proj).joinpath("show-bible.md").write_text(
            f"---\nonboarding: {status}   # comment\ndraft: false\n---\n# Show Bible\n", encoding="utf-8")

    def assertDenied(self, cwd, path):
        code, out = run_hook(GATE, payload(cwd, path))
        self.assertEqual(code, 0)
        self.assertIsNotNone(out, f"expected deny for {path}")
        hso = out["hookSpecificOutput"]
        self.assertEqual(hso["hookEventName"], "PreToolUse")
        self.assertEqual(hso["permissionDecision"], "deny")
        self.assertIn("/podcast-writer:podcast-bible", hso["permissionDecisionReason"])

    def assertAllowed(self, cwd, path):
        code, out = run_hook(GATE, payload(cwd, path))
        self.assertEqual((code, out), (0, None), f"expected allow for {path}")

    def test_denies_without_bible(self):
        self.assertDenied(self.proj, "episodes/e1/03-script.md")
        self.assertDenied(self.proj, self.proj / "seasons" / "s1" / "season-plan.md")

    def test_denies_pending_bible(self):
        self.bible("pending")
        self.assertDenied(self.proj, "episodes/e1/03-script.md")

    def test_allows_complete_bible(self):
        self.bible("complete")
        self.assertAllowed(self.proj, "episodes/e1/03-script.md")
        # cwd inside the episode folder: bible found in a parent
        self.assertAllowed(self.proj / "episodes" / "e1", "03-script.md")

    def test_never_blocks_bible_profile_examples_or_outside(self):
        self.assertAllowed(self.proj, "show-bible.md")
        self.assertAllowed(self.proj, "show-profile/voice.md")
        self.assertAllowed(self.proj, "notes/todo.md")
        self.assertAllowed(self.proj, "examples/fa-solo/episodes/demo/03-script.md")
        self.assertAllowed(self.proj, "episodes/e1/show-bible.md")

    def test_bible_must_be_at_project_level(self):
        self.bible("complete", where=self.proj / "episodes")
        self.assertDenied(self.proj, "episodes/e1/03-script.md")

    def test_internal_errors_are_silent(self):
        self.assertEqual(run_hook(GATE, None, raw="not json"), (0, None))
        self.assertEqual(run_hook(GATE, None, raw=""), (0, None))
        self.assertEqual(run_hook(GATE, {"tool_name": "Write"}), (0, None))


class LintTest(unittest.TestCase):
    def setUp(self):
        self.proj = Path(tempfile.mkdtemp())
        self.ep = self.proj / "episodes" / "e1"
        self.ep.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.proj)

    def lint(self, name, src=None, text=None):
        p = self.ep / name
        if src:
            shutil.copy(src, p)
        else:
            p.write_text(text, encoding="utf-8")
        return run_hook(LINT, payload(self.proj, p, "Edit"))

    def test_persian_findings(self):
        code, out = self.lint("01-research.md", src=FIX / "fa_sample.md")
        self.assertEqual(code, 0)
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        self.assertIn("Persian orthography (12", ctx)
        self.assertIn("1350 -> ۱۳۵۰", ctx)
        self.assertLessEqual(len(ctx.splitlines()), 31)

    def test_social_limits(self):
        code, out = self.lint("07-social.md", src=FIX / "social_sample.md")
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("OVER LIMIT 300/280", ctx)

    def test_silent_when_clean_or_not_episode(self):
        self.assertEqual(self.lint("03-script.md", src=FIX / "fa_clean.md"), (0, None))
        self.assertEqual(self.lint("notes.txt", text="سال 1350 " * 10), (0, None))
        other = self.proj / "README.md"
        shutil.copy(FIX / "fa_sample.md", other)
        self.assertEqual(run_hook(LINT, payload(self.proj, other)), (0, None))
        self.assertEqual(run_hook(LINT, None, raw="{bad"), (0, None))

    def test_long_output_is_capped(self):
        text = "\n".join(f"در سال {1300 + i} نان ارزان بود و مردم خوشحال بودند." for i in range(60))
        code, out = self.lint("01-research.md", text=text)
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertLessEqual(len(ctx.splitlines()), 31)
        self.assertIn("more line(s)", ctx)


class HooksJsonTest(unittest.TestCase):
    def test_hooks_json(self):
        data = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        pre = data["hooks"]["PreToolUse"][0]
        post = data["hooks"]["PostToolUse"][0]
        self.assertEqual(pre["matcher"], "Write|Edit")
        self.assertEqual(post["matcher"], "Write|Edit")
        self.assertIn("gate.py", pre["hooks"][0]["command"])
        self.assertIn("lint.py", post["hooks"][0]["command"])
        self.assertTrue((ROOT / "hooks" / "scripts" / "run-hook.sh").is_file())

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_launcher_passes_stdin_and_exits_zero(self):
        proj = Path(tempfile.mkdtemp())
        try:
            (proj / "episodes").mkdir()
            data = json.dumps(payload(proj, "episodes/x.md")).encode("utf-8")
            launcher = (ROOT / "hooks" / "scripts" / "run-hook.sh").as_posix()
            p = subprocess.run(["sh", launcher, "gate.py"], input=data, capture_output=True, timeout=60)
            self.assertEqual(p.returncode, 0)
            self.assertIn(b'"deny"', p.stdout)
            p = subprocess.run(["sh", launcher, "missing.py"], input=data, capture_output=True, timeout=60)
            self.assertEqual((p.returncode, p.stdout), (0, b""))
        finally:
            shutil.rmtree(proj)


if __name__ == "__main__":
    unittest.main()
