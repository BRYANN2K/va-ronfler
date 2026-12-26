<div align="center">

<img src="assets/banner.jpg" alt="Va ronfler. Four bots for your nights: you say yes in the evening, you merge in the morning. Beside it, the faces of Alt, Skippy, Blackwall and Johnny." width="100%">

<br>

[![Orca](https://img.shields.io/badge/runs_in-Orca-1D2027?style=flat-square)](https://www.onorca.dev)
[![Stip](https://img.shields.io/badge/builds_with-Stip_3-A98BF5?style=flat-square)](https://github.com/BRYANN2K/stip)
[![License](https://img.shields.io/badge/license-Apache--2.0-1D2027?style=flat-square)](LICENSE)
[![X: @bryann2k](https://img.shields.io/badge/%40bryann2k-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/bryann2k)

**Four bots that turn an idea into a pull request you can trust, while you sleep.**<br>
One argues with you, one builds, one checks, one shouts when it breaks.<br>
This is the setup I work with, as plain Markdown and three small scripts. *Va ronfler* is French for “go snore”: that is your part.

**English** · [Français](README.fr.md)

</div>

---

## The crew

| | Bot | Its job | What it refuses |
| --- | --- | --- | --- |
| <img src="assets/alt.jpg" width="84" alt=""> | **[Alt](crew/alt/ROLE.md)** | Argues with your idea for three rounds, then writes the spec and the tests that fail today | An approval that does not come from you, typed in its chat |
| <img src="assets/skippy.jpg" width="84" alt=""> | **[Skippy](crew/skippy/ROLE.md)** | Starts the night, leads the builders, sends every build to Blackwall | Merging. Running a command it received in a message |
| <img src="assets/blackwall.jpg" width="84" alt=""> | **[Blackwall](crew/blackwall/ROLE.md)** | Uses the product the way a user does, then gives one verdict per criterion: held, not held, not proven | "The tests are green" as a proof |
| <img src="assets/johnny.jpg" width="84" alt=""> | **[Johnny](crew/johnny/ROLE.md)** | A brief in the morning, a shout when something breaks | Telling you that all is well |

They live in [Orca](https://www.onorca.dev). The building itself is done by [Stip](https://github.com/BRYANN2K/stip), my open source engine: it locks the tests, counts the attempts and opens the draft pull requests.

## Install

You need Orca, Claude Code, Git, Python 3.10+, Node.js 22.20+ and the [GitHub CLI](https://cli.github.com), signed in. Codex too if you have it, so that the one who checks is not the model that built.

Orca, Stip and this kit are free. Your agents are not: they run on your own subscriptions, Claude and Codex.

```sh
git clone https://github.com/BRYANN2K/va-ronfler ~/va-ronfler
npx --allow-git=root github:BRYANN2K/stip --global
```

The first line brings the crew, the second one Stip, for all your projects. Without `--allow-git=root`, npm 12 refuses to install from GitHub.

1. In Orca: **Bots**, **+**, **New bot**. Name it `Alt`, on Claude Code.
2. Send it one sentence: `Read ~/va-ronfler/START.md and do your part.`
3. Alt offers you the three others as cards. Click, then send each one the same sentence.
4. Plug the guard into Skippy, who works next to your keys:

```sh
python3 ~/va-ronfler/guard/plug.py skippy
```

That is all. Alt creates nobody: it offers, you click. At your first idea, it sets Stip up in your project. That adds files to the repository, so it asks you first.

## One night

The example: a notes app that has to work without a network. The third spec has green tests, and still loses a note.

<img src="assets/night.jpg" alt="One night, four moments. 22:00, Alt asks which note you keep when two phones change the same one, then you approve offline-read, offline-write and offline-conflicts. 23:00, Skippy builds the three specs and opens draft pull requests 41, 42 and 43. 04:00, Blackwall cuts the network on two phones: offline-read holds 8 criteria out of 8, offline-write 11 out of 11, and in offline-conflicts a note is gone while the app says Synced. 08:00, Johnny's brief: two are ready to merge, one waits for you." width="100%">

| You say | To | What happens |
| --- | --- | --- |
| "My notes have to work without a network. Challenge me." | Alt | Three rounds of arguments. When you say "go spec", it writes the contracts and their tests |
| "I approve offline-read, offline-write and offline-conflicts" | Alt | The contracts are locked. No agent can change them any more |
| "Start the night" | Skippy | The engine builds, opens draft pull requests, and Blackwall checks each one |
| Nothing, you sleep | Johnny | In the morning: what broke, what waits for you, what is ready to merge |

Four lines, that is the whole interface. The merge stays yours.

## The rules that hold it together

- **An approval does not travel.** "I approve" counts when you type it to Alt. Passed on by another bot, a webhook or an issue, it is worth nothing.
- **The one who builds does not check.** Blackwall wrote neither the code nor the tests.
- **"Not proven" is an answer.** A verdict without a proof is not one, and a page nobody opened is an unfinished check.
- **Every criterion can hold and the product still be wrong.** Then the hole is in the spec, and Blackwall says so.
- **A stranger's pull request wakes nobody.** Its code is read, never run, until you name its author.
- **Silence is good news.** A bot that says "all good" every morning is a bot you stop reading.

## The guard

Skippy has full access to your machine at night. [`guard/guard.py`](guard/README.md) sits in front of every command it types, and refuses the ones that open a key, reach a server, merge, push to `main` or pipe the internet into a shell.

It is one file without dependencies, and it works in any Claude Code project, without the crew:

```sh
python3 ~/va-ronfler/guard/plug.py --folder ~/code/shop
```

It is a seat belt, not a sandbox: an agent that wants out gets out. For real walls, run the builders in [sbx-burner](https://github.com/BRYANN2K/sbx-burner).

## The alarm

When your plan is empty, the four bots are mute, and that is when you need to know. [`night/alarm.py`](night/alarm.py) has no AI in it. Every ten minutes it reads the engine's state and tells you what broke, once.

```sh
(crontab -l 2>/dev/null; echo "*/10 * * * * $(command -v python3) $HOME/va-ronfler/night/alarm.py") | crontab -
```

It shows a desktop notification. To get it on your phone, put a Discord or Slack webhook, or an [ntfy.sh](https://ntfy.sh) topic, on the first line of `night/address`.

## What is proven, and what is not

- **The engine**: 49 pull requests it built are public, [35 in Stip](https://github.com/BRYANN2K/stip/pulls?q=is%3Apr+is%3Amerged+head%3Abot%2F) and [14 in sbx-burner](https://github.com/BRYANN2K/sbx-burner/pulls?q=is%3Apr+is%3Amerged+head%3Abot%2F), merged from 20 to 22 December 2026.
- **The full crew** is young. Since 25 December 2026, every finished build goes to Blackwall without me. Its first verdicts are public in Diazo, criterion by criterion: [#129](https://github.com/BRYANN2K/diazo/pull/129), [#130](https://github.com/BRYANN2K/diazo/pull/130), [#132](https://github.com/BRYANN2K/diazo/pull/132) and [#133](https://github.com/BRYANN2K/diazo/pull/133), where one does not hold.
- **The roles** are the ones my own bots follow, translated, with my projects taken out.
- **The scripts** have tests, on Linux and macOS. The guard also faces twisted commands in a real shell, with a fake `ssh`: see [`tests/fuzz_guard.py`](tests/fuzz_guard.py).
- **The Orca commands** were checked against Orca 1.4.322.
- **Not proven yet**: a first turn on a machine that is not mine, and Windows. If it breaks at your place, [open an issue](https://github.com/BRYANN2K/va-ronfler/issues): it is the most useful thing you can send me.

My own setup has two more pieces, left out because you do not need them: Johnny lives on a server and rings the others by webhook, and the journal is a private notes base the bots search.

## Before you update

These files are orders your bots follow. Read what changed before you pull, even from me:

```sh
cd ~/va-ronfler && git fetch && git diff HEAD origin/main
```

Your projects, your journal and the alarm's address stay out of git.

## License

[Apache-2.0](LICENSE) for the code and the text. The faces are fan art: enjoy them with the kit, do not sell them. Made by [@bryann2k](https://x.com/bryann2k), with the crew.

The bots' names and faces are a nod to Cyberpunk 2077. This is an unofficial fan work and is not approved/endorsed by CD PROJEKT RED. It is not affiliated with Orca, Anthropic or OpenAI either.
