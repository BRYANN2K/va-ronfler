#!/usr/bin/env python3
"""The alarm: it tells you when a night breaks, without any AI.

When your plan is empty every bot is mute, and that is when you need to know. So this one is a
plain script. Run it from cron, every ten minutes:

    */10 * * * * python3 ~/va-ronfler/night/alarm.py

It reads the engine's state in each project of PROJECTS.md, and the disk. It tells a problem once,
and again after three days if it is still there. Nothing to say: it prints nothing.

    python3 night/alarm.py --now    # everything it sees, without sending or remembering anything

Where it goes: the address on the first line of night/address, a Discord or Slack webhook or an
ntfy.sh topic. Without that file, a desktop notification. The address is a password: the file stays
out of git, and the alarm never prints it.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
HOUR = 3600
AGAIN = 3 * 24 * HOUR       # a problem that lasts comes back after that
DISK_FULL = 85              # percent
# What the engine says waits for you, and how long it can wait before it is worth a message.
KINDS = {"question": (0, "asks you something"), "error": (0, "stopped"), "ci": (0, "has a red check the engine gave up on"),
         "unproven": (0, "has a pull request that is not proven"), "review": (24 * HOUR, "has a pull request that waits for you")}
NO_NIGHT = 12 * HOUR        # an approved spec nobody builds


def projects(text):
    """The folders of the table in PROJECTS.md: {name: folder}."""
    found, column = {}, None
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            column = None
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if column is None:
            column = cells.index("Folder") if "Folder" in cells else None
        elif len(cells) > column and not re.fullmatch(r"[-: ]*", cells[column]):
            found[cells[0]] = Path(cells[column]).expanduser()
    return found


def state(folder):
    """The engine's own account of a project, or why it could not be read."""
    if not (folder / ".stip/stip.py").exists():
        return None, f"no Stip engine in {folder}"
    try:
        r = subprocess.run([sys.executable, ".stip/stip.py", "status", "--json"], cwd=folder, capture_output=True, text=True, timeout=120)
        return json.loads(r.stdout), None
    except subprocess.TimeoutExpired:
        return None, "its state takes more than two minutes to read"
    except ValueError:
        return None, "its state cannot be read: " + ((r.stderr or r.stdout).strip().splitlines() or ["no output"])[-1][:200]


def problems(name, model):
    """What is wrong in a project: (key, how long it may wait, the sentence)."""
    run, specs = model.get("run") or {}, {s.get("id"): s for s in model.get("specs") or []}
    if run.get("state") == "interrupted":
        yield f"{name}:run", 0, f"**{name}**: the night stopped on the way ({run.get('label', 'no sign of life')})."
    for item in model.get("needs_you") or []:
        kind, spec = item.get("kind"), specs.get(item.get("id")) or {}
        if kind not in KINDS or (kind == "ci" and spec.get("proven") and (spec.get("ci") or {}).get("budget_left")):
            continue        # the next run repairs that check by itself
        wait, words = KINDS[kind]
        detail = " ".join(str(item.get("text") or "").split())[:300]
        yield f"{name}:{kind}:{item.get('id')}", wait, f"**{name}**: `{item.get('id')}` {words}. {detail}".strip()
    waiting = [s["id"] for s in specs.values() if s.get("status") == "approved"]
    if waiting and run.get("state") != "running":
        yield f"{name}:approved", NO_NIGHT, f"**{name}**: approved, and no night has built it: {', '.join(waiting)}."


def disk(path=HOME):
    use = shutil.disk_usage(path)
    percent = round(100 * use.used / use.total)
    if percent >= DISK_FULL:
        yield "disk", 0, f"**Disk**: {percent}% full, {use.free // 10**9} GB left."


def to_tell(seen, memory, now):
    """The sentences to send, and what to remember once they are sent."""
    told, after = [], {}
    for key, wait, sentence in seen:
        past = memory.get(key) or {"since": now, "told": None}
        if now - past["since"] >= wait and (past["told"] is None or now - past["told"] >= AGAIN):
            told.append(sentence)
            past = {**past, "told": now}
        after[key] = past
    return told, after


def send(text, address, opener=urllib.request.urlopen):
    if not address:
        if shutil.which("osascript"):
            script = 'on run argv\ndisplay notification (item 1 of argv) with title "Va ronfler"\nend run'
            return subprocess.run(["osascript", "-e", script, text], check=True, capture_output=True, timeout=20)
        if shutil.which("notify-send"):
            return subprocess.run(["notify-send", "Va ronfler", text], check=True, capture_output=True, timeout=20)
        return None         # printing is all there is: cron sends it by mail
    if not address.startswith("https://"):
        raise ValueError("night/address must start with https://")
    kind, body = "application/json", {"content": text[:1900], "allowed_mentions": {"parse": []}}
    if "hooks.slack.com" in address:
        body = {"text": text}
    elif "/api/webhooks/" not in address:
        kind, body = "text/plain; charset=utf-8", None
    data = json.dumps(body).encode() if body else text.encode()
    # Discord turns away Python's default User-Agent.
    with opener(urllib.request.Request(address, data, {"Content-Type": kind, "User-Agent": "va-ronfler"}), timeout=20):
        return None


def main(argv=None, home=HOME, now=None):
    options = argparse.ArgumentParser(description="Tells you when a night breaks, without any AI.")
    options.add_argument("--now", action="store_true", help="show everything it sees; send and remember nothing")
    only_look, now = options.parse_args(argv).now, now or time.time()
    try:
        listed = projects((home / "PROJECTS.md").read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("No PROJECTS.md yet: Alt writes it with you on the first turn.", file=sys.stderr)
        return 2
    seen = list(disk(home))
    for name, folder in listed.items():
        model, why = state(folder)
        seen += problems(name, model) if model else [(f"{name}:unreadable", 0, f"**{name}**: {why}.")]
    if only_look:
        print("\n".join(sentence for _, _, sentence in seen) or f"Nothing to say about {len(listed)} project(s).")
        return 0

    notes = home / "night/memory.json"
    try:
        memory = json.loads(notes.read_text())
    except (FileNotFoundError, ValueError):
        memory = {}
    told, after = to_tell(seen, memory, now)
    if told:
        text = "\n".join(told)
        print(text)
        try:
            address = (home / "night/address").read_text().split("\n")[0].strip()
        except FileNotFoundError:
            address = ""
        try:
            send(text, address)
        except Exception as e:  # its message could hold the address, so only its type is shown
            print(f"The alarm could not be sent ({type(e).__name__}). It tries again next time.", file=sys.stderr)
            return 1
    draft = notes.with_suffix(".tmp")
    draft.write_text(json.dumps(after))
    os.replace(draft, notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
