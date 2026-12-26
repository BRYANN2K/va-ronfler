"""Twisted commands in a real shell: whatever runs `ssh`, the guard must have refused.

A fake `ssh` sits first in the PATH and leaves a mark when it is called. The commands are glued
together from harmless pieces (echo, grep, true, that fake ssh), run in an empty folder.

    python3 tests/fuzz_guard.py            # 1500 commands, seed 1
    python3 tests/fuzz_guard.py 20000 7    # more, with another seed
"""
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "guard"))
from guard import refusal  # noqa: E402

PIECES = ["ssh host", "grep 'a|ssh|b' f", "grep 'x' f", "grep -nE 'x|ssh host|y' f", "grep \"a\" f", "echo ok", "true", "echo 'ssh host'", "echo \"ssh host\"",
          "grep 'x", "echo 'y'", "echo \"grep 'foo\"", "\\'", "'", "\"", "$'\\''", "\"$(ssh host)\"", "`ssh host`", "# grep 'x", "rg 'ssh host' f", "git grep 'a; ssh host'",
          "eval 'ssh host'", "bash -c 'ssh host'", "x='ssh host'", "( ssh host )", "{ ssh host; }", "if true; then ssh host; fi", "grep -e 'a' -e 'b; ssh host' f", "'grep '", "grep ''", "echo \"a\\\"\"", "\\\\",
          "'ssh' host", "\"ssh\" host", "\\ssh host", "command ssh host", "env ssh host", "X=1 ssh host", "nohup ssh host", "exec ssh host", "! ssh host", "echo host | xargs ssh", "sh -c \"ssh host\"",
          "bash -lc 'ssh host'", "trap 'ssh host' EXIT", "if ssh host; then :; fi", "while ssh host; do break; done", "until ssh host; do :; done", "for i in 1; do ssh host; done", "f() { ssh host; }; f",
          "find f -exec ssh host \\;", "echo 'ssh host' | sh", "echo 'ssh host' | bash -s", "time ssh host", "python3 -c \"import os; os.system('ssh host')\"", "# note", "true # x \\"]
GLUE = ["; ", " | ", " && ", " || ", "\n", " ", " & ", "", " \\\n "]


def command(rng):
    out = rng.choice(PIECES)
    for _ in range(rng.randint(1, 5)):
        out += rng.choice(GLUE) + rng.choice(PIECES)
    return out


def main(count=1500, seed=1):
    rng, ran, holes = random.Random(seed), 0, []
    with tempfile.TemporaryDirectory() as folder:
        box = Path(folder)
        (box / "bin").mkdir()
        mark = box / "mark"
        fake = box / "bin/ssh"
        fake.write_text(f"#!/bin/sh\n: > '{mark}'\n")
        fake.chmod(0o755)
        (box / "work").mkdir()
        (box / "work/f").write_text("a\nx\n")
        env = {"PATH": f"{box / 'bin'}:/usr/bin:/bin", "HOME": str(box), "GIT_CEILING_DIRECTORIES": str(box)}
        for _ in range(count):
            c = command(rng)
            mark.unlink(missing_ok=True)
            try:
                subprocess.run(["bash", "-c", c], cwd=box / "work", env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
            except subprocess.TimeoutExpired:
                continue
            if mark.exists():
                ran += 1
                if refusal("Bash", {"command": c}) is None:
                    holes.append(c)
    print(f"{count} commands, {ran} really ran ssh, {len(holes)} got past the guard")
    for c in sorted(set(holes), key=len)[:15]:
        print("  hole:", repr(c))
    return 1 if holes else 0


if __name__ == "__main__":
    sys.exit(main(*(int(a) for a in sys.argv[1:3])))
