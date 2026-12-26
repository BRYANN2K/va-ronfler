# First turn

Your owner created you in Orca and sent you here. Do the part that carries your name, then stop. Start no work today.

## Every bot

1. **Take your role.** Read `SOUL.md` and `ROLE.md` in `~/va-ronfler/crew/<your name>/`. Copy your character into your own `SOUL.md`, and add the path of `ROLE.md` there: you read it again before each request.
2. **Check your tools without changing anything**: `gh auth status`, and `python3 .stip/stip.py status` in a project that has it.
3. **Introduce yourself in two lines**, with what is missing.

If this file is not in `~/va-ronfler`, use the folder it is in wherever you read `~/va-ronfler`.

## Alt, in addition

1. **Write `~/va-ronfler/PROJECTS.md`** with your owner, from `PROJECTS.example.md`: which repositories, where, which base branch.
2. **Offer the three others**, one card at a time. Your owner clicks, or not:

   ```sh
   orca bot create --offer --name Blackwall --agent codex \
     --purpose "Say whether a pull request holds its acceptance criteria. First read ~/va-ronfler/START.md and do your part." \
     --watches "Each finished build Skippy sends. Other pull requests only when the owner names them." \
     --does "Uses the product, on the pull request's commit, for each acceptance criterion." \
     --reports "One verdict per criterion, held, not held or not proven, with its proof."
   ```

   ```sh
   orca bot create --offer --name Skippy --agent claude \
     --purpose "Run the nights and lead the builders. First read ~/va-ronfler/START.md and do your part." \
     --watches "The engine stopping, and Blackwall's verdicts." \
     --does "Starts the engine when the owner says so, sends each build to Blackwall." \
     --reports "The pull requests that are ready, and what stopped the others."
   ```

   ```sh
   orca bot create --offer --name Johnny --agent claude \
     --purpose "Watch the nights and shout when something breaks. First read ~/va-ronfler/START.md and do your part." \
     --watches "The engine's state and the journal." \
     --does "A morning brief on weekdays. Silence when there is nothing." \
     --reports "What broke, what waits for the owner, what is ready to merge."
   ```

   No Codex on this machine? Offer Blackwall on another agent, or on another model than the builders. Two agents on the same model share the same blind spots.
3. **Tell your owner to plug in the guard** once Skippy exists: `python3 ~/va-ronfler/guard/plug.py skippy`.

On Linux the command is often `orca-ide`: there, `orca` can be GNOME's screen reader.

## Johnny, in addition

Ask your owner what time the brief should land. Then create it **off**, show it, and let them turn it on:

```sh
orca automations create --bot Johnny --name "Morning brief" --trigger weekdays --time 08:00 --disabled \
  --prompt "Read ~/va-ronfler/crew/johnny/ROLE.md, then send the morning brief. Nothing to say: send nothing."
```

## The journal

One file per day in `~/va-ronfler/journal/`, named `YYYY-MM-DD.md`. One line per decision or lasting fact, never a chat log, never a secret:

```
- **HH:MM | <bot>** <subject>. Fact: <what was decided or seen, with its proof>. Next: <who does what>.
```
