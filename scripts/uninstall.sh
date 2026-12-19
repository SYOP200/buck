#!/usr/bin/env sh
set -eu

PREFIX="${BUCK_PREFIX:-$HOME/.local}"
rm -f "$PREFIX/bin/bck" "$PREFIX/bin/buck-tui"
printf 'buck-tui launchers removed from %s/bin.\n' "$PREFIX"
printf 'Session/configuration data under ~/.buck was not removed.\n'
printf 'Remove it manually if desired: rm -rf ~/.buck\n'
