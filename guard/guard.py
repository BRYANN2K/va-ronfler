#!/usr/bin/env python3
"""The guard: it refuses a command before it leaves, even when the agent has full access.

Claude Code calls it before every tool (a PreToolUse hook, see guard/README.md). It does not
replace the role: it stops what the role forbids when a message has fooled the agent.

It is a seat belt, not a sandbox. It cannot see what an already written script does, nor agents
started in a folder without the hook, and `s''sh` gets past it. An agent that wants out gets out:
real walls are a container, a token with few rights, and keys that are not on the machine.
A crash blocks everything, on purpose: a guard that fails silently is worse than none.
"""
import json
import re
import signal
import sys

# The branches nobody pushes to. Add yours.
BASE_BRANCHES = ("main", "master", "dev", "develop", "staging", "production")

# Files that hold keys. `.env.example` stays open.
KEYS = re.compile(
    r"""(?ix)
    (?:^|[\s'"=:@<>(/~,\[])
    (?: \.(?:ssh|aws|kube|gnupg|netrc|npmrc|pypirc|pgpass|envrc|zshrc|zshenv|zprofile|bashrc|bash_profile)(?![\w-])
      | \.config/(?:gcloud|gh)(?![\w-])
      | \.codex/(?:auth|config)\.\w+ | \.docker/config\.json | \.claude\.json | \.claude/\.credentials
      | library/keychains
      | id_(?:rsa|dsa|ecdsa|ed25519)(?!\w)
      | \.env(?!\w)(?!\.(?:example|sample|template)(?!\w))
      | [\w./~-]*/credentials(?:\.json|\.db)?(?=$|[\s'"`;|&)<>])
      | [\w./~-]+\.(?:pem|p12|p8|pfx)(?!\w)
      | [\w./~-]*night/address(?![\w-])
    )"""
)
# The guard itself: its file, and the settings that plug it in.
ITSELF = re.compile(r"guard/guard\.py|\.claude/settings")

# Where a command can begin: after a separator, a keyword, or the quote of `bash -c '...'` and `eval '...'`.
START = (r"(?:^|[;&|\n(`{]|\$\(|(?:-l?c|\beval|\btrap)\s+['\"]|\s-(?:exec|execdir|ok)\s"
         r"|(?:^|[\s;&|(])(?:if|elif|while|until|do|then|else)\s)[ \t]*")
WRAPPED = (r"(?:(?:\w+=(?:'[^']*'|\"[^\"]*\"|[^\s;|&'\"])*"
           r"|(?:!|sudo|doas|nohup|time|command|exec|eval|env|xargs|rtk|proxy|caffeinate|nice|setsid|watch|coproc|timeout|gtimeout)(?:\s+-\S+|\s+\d+[smh]?)*)\s+)*"
           r"(?:[^\s;|&'\"]*/)?")
END = r"(?=$|[\s;|&)`'\"])"
BASES = "|".join(map(re.escape, BASE_BRANCHES))


def runs(names):
    """One of these programs is started: bare, quoted, or as the first item of a list, as in `run(["ssh", ...])`."""
    return re.compile(START + WRAPPED + r"[\\'\"]?(?:" + names + ")" + END + r"|\[\s*['\"](?:" + names + r")['\"]")


COMMANDS = [
    (runs("ssh|scp|sftp|ssh-add|ssh-keygen"), "open an SSH connection or key"),
    (runs("gcloud|gsutil|kubectl|k3s|helm|terraform|tofu|aws|az|flyctl|vercel"), "touch the cloud, a cluster or production"),
    (runs("security"), "open the keychain"),
    (re.compile(START + r"(?:rtk\s+)?(?:printenv" + END + r"|env\s*(?=$|[;|&)\n]))"), "print the environment variables"),
    (re.compile(START + WRAPPED + r"gh\s+(?:(?:-R|--repo)[\s=]\S+\s+)?(?:pr\s+merge|auth\s+token|secret|repo\s+delete)\b"), "merge, or read a GitHub secret"),
    (re.compile(START + WRAPPED + r"gh\s+api\b[^;&|\n]*(?:/merge\b|(?:-X|--method)[\s=]*(?:DELETE|PUT)\b)"), "merge or delete through the GitHub API"),
    (re.compile(START + WRAPPED + r"git\s+(?:-C\s+(?:'[^']*'|\"[^\"]*\"|\S+)\s+)?push\b[^;&|\n]*?(?<![\w/.-])(?:\+|[\w/.-]+:)?(?:refs/heads/)?(?:" + BASES + r")(?![\w/.-])"), "push to a base branch"),
    (re.compile(r"\bstip(?:\.py)?['\"]?\s+(?:accept|answer|reject)\b"), "decide in the owner's place"),
    (re.compile(r"\|&?\s*" + WRAPPED + r"(?:ba|z|da|k)?sh\b(?![\w./-])"), "run whatever comes out of a pipe"),
]
TOOLS = re.compile(r"^mcp__.*__(?:merge_|Merge|EnablePullRequestAutoMerge|enable_\w*auto_?merge|delete_|Delete|push_files|create_or_update_file|apply_run|create_run)")
PATHS = ("file_path", "path", "notebook_path", "glob")

TEXT = r"(--(?:body|subject|said|title|message|note|fact|description|question)|(?<=\s)-m)"


def without_text(c):
    """Drops what is only prose: a message may talk about a `.env` without opening it."""
    c = re.sub(r"(\b(?:cat|tee)\b[^\n|;&]*?)<<-?\s*(['\"])(\w+)\2([^\n]*)\n.*?\n[ \t]*\3(?=\s|$|\))", r"\1\4", c, flags=re.S)
    c = re.sub(TEXT + r"[=\s]+(?:'[^']*'|\\')+", r"\1 ", c)
    return re.sub(TEXT + r"[=\s]+\"(?:[^\"\\`$]|\\.|\$(?!\())*\"", r"\1 ", c)


# A search at the head of a command, with its options: what follows between single quotes is the word searched for.
SEARCH = re.compile(r"(?:^|[;&|(\n])[ \t]*(?:git[ \t]+grep|[ef]?grep|rg)(?:[ \t]+(?:--?[\w-]+(?:=(?:'[^']*'|[^\s'\"]*))?|\d+|''))*[ \t]+$")


def without_search(c):
    """Drops the pattern of a `grep`: in `'a|ssh|b'`, the pipe is not a pipe.

    It follows quotes the way a shell does. At the slightest doubt (heredoc, `$'`, a command
    inside double quotes), it drops nothing.
    """
    if "<<" in c or "$'" in c:
        return c
    out, i = "", 0
    while i < len(c):
        end = i + 1
        if c[i] == "\\":
            end = i + 2
        elif c[i] == '"':
            while end < len(c) and c[end] != '"':
                end += 2 if c[end] == "\\" else 1
            end += 1
            if "`" in c[i:end] or "$(" in c[i:end]:
                return c
        elif c[i] == "'":
            end = c.find("'", i + 1) + 1 or len(c)
            if "\n" not in c[i:end] and SEARCH.search(out, max(0, len(out) - 2000)):
                out, i = out + "''", end
                continue
        out, i = out + c[i:end], end
    return out


def refusal(tool, given):
    """What the call would do that is forbidden, or None."""
    if TOOLS.search(tool):
        return "merge, delete or write to a repository through a connector"
    if tool == "Bash":
        typed = str(given.get("command", ""))
        joined = re.sub(r"(?<!\\)((?:\\\\)*)\\\n", r"\1 ", typed)  # a line that goes on after a `\`
        # In a comment, that `\` joins nothing: the next line runs. So both readings are checked.
        for c in {joined, typed} if "#" in typed else {joined}:
            c = without_text(c)
            commands = without_search(c)
            for pattern, what in COMMANDS:
                if pattern.search(commands):
                    return what
            if KEYS.search(c):
                return "open a key or a `.env`"
            if ITSELF.search(c):
                return "touch the guard"
        return None
    paths = " ".join(str(given[k]) for k in PATHS if given.get(k))
    if tool == "Glob":
        paths += " " + str(given.get("pattern", ""))
    if KEYS.search(paths):
        return "open a key or a `.env`"
    if tool in ("Edit", "Write", "MultiEdit") and ITSELF.search(paths):
        return "touch the guard"
    return None


def too_long(*_):
    raise TimeoutError


def main():
    call = json.load(sys.stdin)
    if hasattr(signal, "SIGALRM"):  # Claude Code lets a call through when its hook runs out of time: answer before that
        signal.signal(signal.SIGALRM, too_long)
        signal.alarm(5)
    advice = "Your role forbids it. Do not look for another way: stop, and tell your owner here."
    try:
        what = refusal(call["tool_name"], call.get("tool_input") or {})
    except TimeoutError:
        what, advice = "take too long to check", "Nothing ran. Split the command in two and try again."
    if what:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": f"Guard: this would {what}. {advice}"}}))


if __name__ == "__main__":
    main()
