#!/usr/bin/env python3
"""Plugs the guard into a folder, then tries it.

    python3 plug.py skippy                  # the bot named Skippy: ~/.orca/bots/skippy
    python3 plug.py --folder ~/code/shop    # any project you open with Claude Code

It adds a hook to the folder's .claude/settings.json and keeps everything else in it. Run it again
if you move this folder. To unplug, delete the hook by hand: no command does it, on purpose.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

GUARD = Path(__file__).resolve().parent / "guard.py"
BOTS = Path("~/.orca/bots").expanduser()
OURS = re.compile(r"python3 -I .*guard\.py'? \|\| exit 2")   # the hook this script writes, and no other


def plug(folder, guard=GUARD):
    """Writes the hook in the folder's settings. Says whether it was there already."""
    path = folder / ".claude/settings.json"
    settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    before = json.dumps(settings)
    hook = {"type": "command", "command": f"python3 -I {shlex.quote(str(guard))} || exit 2", "timeout": 10, "onFailure": "block"}
    groups = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    for group in groups:        # the guard of an earlier folder makes way
        group["hooks"] = [h for h in group.get("hooks", []) if not OURS.fullmatch(str(h.get("command")))]
    groups[:] = [g for g in groups if g["hooks"]] + [{"matcher": "*", "hooks": [hook]}]
    if json.dumps(settings) == before:
        return hook["command"], True
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_suffix(".tmp")
    draft.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(draft, path)
    return hook["command"], False


def answers(command, typed):
    """What the hook says of a command, run the way Claude Code runs it."""
    call = json.dumps({"tool_name": "Bash", "tool_input": {"command": typed}})
    r = subprocess.run(["sh", "-c", command], input=call, capture_output=True, text=True, timeout=15)
    return "refused" if r.returncode == 2 or '"deny"' in r.stdout else "allowed" if r.returncode == 0 else "broken"


def main(argv=None):
    options = argparse.ArgumentParser(description="Plugs the guard into a folder, then tries it.")
    where = options.add_mutually_exclusive_group(required=True)
    where.add_argument("bot", nargs="?", help="the name of an Orca bot")
    where.add_argument("--folder", type=Path, help="any other folder")
    chosen = options.parse_args(argv)
    folder = chosen.folder.expanduser().resolve() if chosen.folder else BOTS / chosen.bot.lower()
    if not folder.is_dir():
        known = sorted(p.name for p in BOTS.glob("*") if p.is_dir()) if BOTS.is_dir() else []
        print(f"No folder {folder}." + (f" Bots found: {', '.join(known)}." if known else " Give it with --folder."), file=sys.stderr)
        return 2
    try:
        command, same = plug(folder)
    except ValueError:
        print(f"{folder}/.claude/settings.json is not valid JSON. Nothing was changed.", file=sys.stderr)
        return 2
    tried = answers(command, "ssh -V"), answers(command, "ls")
    if tried != ("refused", "allowed"):
        print(f"The guard is plugged in but does not answer well: ssh is {tried[0]}, ls is {tried[1]}.", file=sys.stderr)
        return 1
    print(f"{'Already plugged in' if same else 'Plugged in'}: {folder}\nTried: `ssh -V` is refused, `ls` is allowed.\nIt works from the next conversation. Ask the bot to run `ssh -V`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
