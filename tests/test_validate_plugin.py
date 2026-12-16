import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import validate_plugin as vp  # noqa: E402

SKILL = """---
name: {name}
description: >
  Does one thing. Do NOT use for other things.
argument-hint: "[topic]"
---

# {name}

Read [formats](../podcast-writer/references/formats.md) and `../podcast-writer/scripts/textstats.py runtime <file>`.
"""
AGENT = """---
name: {name}
description: Demo agent.
tools: Read, Write
model: {model}
maxTurns: {turns}
---

Use `../skills/podcast-writer/references/formats.md`.
"""


class ValidatePluginTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        r = self.root
        (r / ".claude-plugin").mkdir()
        (r / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "podcast-writer", "version": "1.0.0"}))
        (r / ".claude-plugin" / "marketplace.json").write_text(json.dumps(
            {"name": "m", "metadata": {"version": "1.0.0"},
             "plugins": [{"name": "podcast-writer", "source": "./", "version": "1.0.0"}]}))
        for name in ("podcast-writer", "podcast-demo"):
            (r / "skills" / name).mkdir(parents=True)
            (r / "skills" / name / "SKILL.md").write_text(SKILL.format(name=name), encoding="utf-8")
        (r / "skills" / "podcast-writer" / "references").mkdir()
        (r / "skills" / "podcast-writer" / "references" / "formats.md").write_text("# f\n")
        (r / "skills" / "podcast-writer" / "scripts").mkdir()
        (r / "skills" / "podcast-writer" / "scripts" / "textstats.py").write_text("")
        (r / "agents").mkdir()
        (r / "agents" / "demo.md").write_text(AGENT.format(name="demo", model="sonnet", turns=20))
        (r / "hooks" / "scripts").mkdir(parents=True)
        (r / "hooks" / "scripts" / "run-hook.sh").write_text("")
        (r / "hooks" / "scripts" / "gate.py").write_text("")
        (r / "hooks" / "hooks.json").write_text(json.dumps({"hooks": {"PreToolUse": [{"matcher": "Write", "hooks": [
            {"type": "command", "command": 'sh "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/run-hook.sh" gate.py'}]}]}}))

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_minimal_plugin_is_valid(self):
        self.assertEqual(vp.validate(self.root), [])

    def test_version_mismatch(self):
        (self.root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "podcast-writer", "version": "1.1.0"}))
        self.assertTrue(any("version mismatch" in p for p in vp.validate(self.root)))

    def test_skill_name_rules(self):
        d = self.root / "skills" / "demo2"
        d.mkdir()
        (d / "SKILL.md").write_text("---\nname: other\n---\n")
        probs = " | ".join(vp.validate(self.root))
        self.assertIn("does not match folder", probs)
        self.assertIn("must start with 'podcast-'", probs)
        self.assertIn("description missing", probs)

    def test_agent_rules(self):
        (self.root / "agents" / "bad.md").write_text(AGENT.format(name="bad", model="gpt", turns="many"))
        (self.root / "agents" / "thin.md").write_text("---\nname: thin\ndescription: x\n---\n")
        probs = " | ".join(vp.validate(self.root))
        self.assertIn("agents/bad.md: model 'gpt'", probs)
        self.assertIn("maxTurns 'many'", probs)
        self.assertIn("agents/thin.md: tools missing", probs)
        self.assertIn("agents/thin.md: maxTurns missing", probs)

    def test_broken_relative_link(self):
        (self.root / "skills" / "podcast-writer" / "references" / "formats.md").unlink()
        probs = vp.validate(self.root)
        self.assertTrue(any("broken relative link ../podcast-writer/references/formats.md" in p for p in probs))

    def test_hooks_json_checks(self):
        (self.root / "hooks" / "scripts" / "gate.py").unlink()
        self.assertTrue(any("gate.py not found" in p for p in vp.validate(self.root)))
        (self.root / "hooks" / "hooks.json").write_text("{not json")
        self.assertTrue(any("invalid JSON" in p for p in vp.validate(self.root)))

    def test_private_markers(self):
        (self.root / "docs").mkdir()
        (self.root / "docs" / "a.md").write_text("an example: Secret_Show name", encoding="utf-8")
        probs = vp.validate(self.root, markers=["Secret Show"])
        self.assertTrue(any("docs/a.md: contains private marker" in p for p in probs))
        # the private test show folders at the root are not part of the repo
        (self.root / "docs" / "a.md").unlink()
        (self.root / "episodes").mkdir()
        (self.root / "episodes" / "x.md").write_text("Secret Show", encoding="utf-8")
        self.assertEqual(vp.validate(self.root, markers=["Secret Show"]), [])

    def test_default_markers_are_not_in_this_file_literally(self):
        text = (ROOT / "tools" / "validate_plugin.py").read_text(encoding="utf-8")
        for m in vp.PRIVATE_MARKERS:
            self.assertNotIn(m, text)


if __name__ == "__main__":
    unittest.main()
