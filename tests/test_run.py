"""night/run.sh with a fake engine and a fake Orca: what it runs, what it tells Skippy."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Run(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)
        self.project, self.bin = Path(self.box.name) / "my shop", Path(self.box.name) / "bin"
        (self.project / ".stip").mkdir(parents=True)
        self.bin.mkdir()
        self.log = Path(self.box.name) / "log"
        self.command("caffeinate", 'shift; case "$1" in sleep) echo "awake $2" >> "$LOG";; *) exec "$@";; esac')
        (self.project / ".stip/stip.py").write_text("import os, sys\nopen(os.environ['LOG'], 'a').write('engine ' + ' '.join(sys.argv[1:]) + '\\n')\nsys.exit(int(os.environ.get('CODE', 0)))\n")

    def command(self, name, script):
        (self.bin / name).write_text(f"#!/bin/sh\n{script}\n")
        (self.bin / name).chmod(0o755)

    def night(self, *args, **env):
        for tool in ("bash", "python3", "basename", "sh"):
            if not (self.bin / tool).exists():
                (self.bin / tool).symlink_to(shutil.which(tool))
        r = subprocess.run(["bash", str(ROOT / "night/run.sh"), *args], cwd=self.project, capture_output=True, text=True, timeout=30,
                           env={"PATH": str(self.bin), "LOG": str(self.log), "HOME": os.environ.get("HOME", "/"), **env})
        return r, self.log.read_text() if self.log.exists() else ""

    def test_runs_the_engine_then_wakes_skippy(self):
        self.command("orca", 'for a in "$@"; do echo "[$a]" >> "$LOG"; done')
        r, log = self.night("--only", "offline-conflicts")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(log.startswith("engine run --only offline-conflicts\n"), log)
        self.assertIn("[bot:Skippy]\n[--chat]\n[new]\n[--type]\n[handoff]\n[--subject]\n[The engine of my shop stopped]", log)
        self.assertIn("Exit code: 0.", log)
        self.assertTrue(log.endswith("awake 2700\n"), log)

    def test_the_exit_code_of_the_engine_is_kept(self):
        self.command("orca", 'echo "$*" >> "$LOG"')
        r, log = self.night(CODE="3")
        self.assertEqual(r.returncode, 3)
        self.assertIn("Exit code: 3.", log)

    def test_without_orca_it_says_so(self):
        r, log = self.night()
        self.assertEqual(r.returncode, 0)
        self.assertIn("engine run", log)
        self.assertIn("checked by hand", r.stderr)

    def test_orca_ide_comes_first(self):
        self.command("orca", 'echo "screen reader" >> "$LOG"')
        self.command("orca-ide", 'echo "orca-ide" >> "$LOG"')
        self.assertIn("orca-ide", self.night()[1])
        self.assertNotIn("screen reader", self.log.read_text())

    def test_no_engine_no_night(self):
        (self.project / ".stip/stip.py").unlink()
        r, log = self.night()
        self.assertEqual((r.returncode, log), (2, ""))
        self.assertIn("Alt sets it up", r.stderr)


if __name__ == "__main__":
    unittest.main()
