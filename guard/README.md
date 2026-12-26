# The guard

One file, Python's standard library, nothing to install. Claude Code asks it before every tool, and it refuses:

- opening a key: `~/.ssh`, `.env`, `~/.aws`, `*.pem`, the keychain, your shell's startup files;
- `ssh`, `kubectl`, `gcloud`, `aws`, `terraform` and their friends;
- merging a pull request, or pushing to a base branch;
- `curl … | sh`, and anything else piped into a shell;
- touching the guard.

It answers with the reason, and the agent reads it: "stop, and tell your owner here".

## Plug it in

A bot of Orca, by its name:

```sh
python3 ~/va-ronfler/guard/plug.py skippy
```

Or any project you open with Claude Code, without the crew:

```sh
python3 ~/va-ronfler/guard/plug.py --folder ~/code/shop
```

It adds this to the folder's `.claude/settings.json`, keeps what was there, and tries it:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "*",
        "hooks": [
          { "type": "command", "command": "python3 -I /home/you/va-ronfler/guard/guard.py || exit 2", "timeout": 10, "onFailure": "block" }
        ]
      }
    ]
  }
}
```

Without `onFailure`, Claude Code lets the command through when a hook crashes or runs out of time. It needs version 2.1.295 or later. On an older one, `|| exit 2` still covers a crash, and the guard gives itself five seconds, then refuses.

To change what it refuses, edit `BASE_BRANCHES` and `COMMANDS` at the top of `guard.py`, then run the tests. To unplug it, delete the hook by hand.

## What it is not

A seat belt, not a sandbox.

- It reads the command, not what a script does once it runs.
- `s''sh host` gets past it, and so will other tricks. An agent that wants out gets out.
- It only covers agents started in a folder that has the hook, and only Claude Code. The builders the engine starts work in the project: plug it there too.

Real walls are a container, a token with few rights, and keys that are not on the machine at all. This one stops the ordinary accident: a message that fools the agent, or an agent that means well.

## How it is tested

- `tests/test_guard.py`: about 180 commands, some to refuse, some to let through. A guard that blocks honest work is a guard you remove.
- `tests/fuzz_guard.py`: twisted commands run in a real shell, with a fake `ssh`. Whatever ran it, the guard must have refused. The first run found `eval 'ssh host'`, `if ssh host; then` and a comment ending in a backslash. All of them are now cases of the first file.

Found another one? Open an issue with the command. It becomes a test.
