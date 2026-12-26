"""Plugging the guard in: the user's own settings survive, and the hook answers."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "guard"))
import plug  # noqa: E402


class Plug(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.folder = Path(self.box.name) / "a folder with spaces"
        (self.folder / ".claude").mkdir(parents=True)
        self.settings = self.folder / ".claude/settings.json"

    def tearDown(self):
        self.box.cleanup()

    def run_it(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "guard/plug.py"), *args], capture_output=True, text=True, timeout=60)

    def test_keeps_what_was_there(self):
        mine = {"model": "opus", "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 my-guard.py"}]}], "Stop": [{"hooks": [{"type": "command", "command": "say done"}]}]}}
        self.settings.write_text(json.dumps(mine))
        self.assertEqual(self.run_it("--folder", str(self.folder)).returncode, 0)
        after = json.loads(self.settings.read_text())
        self.assertEqual(after["model"], "opus")
        self.assertEqual(after["hooks"]["Stop"], mine["hooks"]["Stop"])
        self.assertEqual(after["hooks"]["PreToolUse"][0], mine["hooks"]["PreToolUse"][0])
        self.assertEqual(after["hooks"]["PreToolUse"][1]["hooks"][0]["onFailure"], "block")

    def test_twice_is_once_and_a_moved_guard_replaces_the_old_one(self):
        plug.plug(self.folder, Path("/old place/guard/guard.py"))
        self.assertIn("Plugged in", self.run_it("--folder", str(self.folder)).stdout)
        before = self.settings.read_text()
        self.assertIn("Already plugged in", self.run_it("--folder", str(self.folder)).stdout)
        self.assertEqual(self.settings.read_text(), before)
        self.assertEqual(before.count("guard.py"), 1)
        self.assertNotIn("/old place/", before)

    def test_unreadable_settings_are_left_alone(self):
        self.settings.write_text("{ not json")
        self.assertEqual(self.run_it("--folder", str(self.folder)).returncode, 2)
        self.assertEqual(self.settings.read_text(), "{ not json")

    def test_no_such_bot(self):
        r = self.run_it("nobody-by-that-name")
        self.assertEqual(r.returncode, 2)
        self.assertIn("No folder", r.stderr)

    def test_a_missing_guard_blocks_everything(self):
        """The hook must fail closed: no file, no Python, no tool call."""
        command, _ = plug.plug(self.folder, Path("/nowhere/guard/guard.py"))
        self.assertEqual(plug.answers(command, "ls"), "refused")


if __name__ == "__main__":
    unittest.main()
