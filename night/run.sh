#!/usr/bin/env bash
# One night of one project. Run it from the project's folder, with stip.py run's own options if any.
# It keeps a Mac awake. When the engine stops, it wakes Skippy, who sends each pull request to
# Blackwall, and the Mac stays up 45 minutes more for that check.
set -u
project=$(basename "$PWD")
[ -f .stip/stip.py ] || { echo "No Stip engine in $PWD. Alt sets it up with the project's first spec." >&2; exit 2; }

# On Linux, /usr/bin/orca is often GNOME's screen reader: Orca's command is orca-ide there.
orca=$(command -v orca-ide || command -v orca || true)
awake() { if command -v caffeinate >/dev/null; then caffeinate -is "$@"; else "$@"; fi; }

awake python3 .stip/stip.py run "$@"
code=$?

{ [ -n "$orca" ] && "$orca" orchestration send --to bot:Skippy --chat new --type handoff \
  --subject "The engine of $project stopped" \
  --body "Folder: $PWD. Exit code: $code. Read python3 .stip/stip.py status, then do 'After each build: Blackwall' in your role."; } \
  || echo "Skippy could not be told: have the pull requests checked by hand." >&2

if command -v caffeinate >/dev/null; then caffeinate -is sleep "${NIGHT_AWAKE:-2700}"; fi
exit $code
