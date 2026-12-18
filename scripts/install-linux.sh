#!/usr/bin/env sh
set -eu
if command -v apt-get >/dev/null 2>&1; then
  :
elif command -v pacman >/dev/null 2>&1; then
  :
elif command -v dnf >/dev/null 2>&1; then
  :
else
  printf 'Unsupported Linux distribution.\n' >&2
  exit 1
fi
tmp="${TMPDIR:-/tmp}/buck-install.$$"
curl -fsSL "${BUCK_INSTALLER_URL:-https://raw.githubusercontent.com/SYOP200/buck/main/scripts/install.sh}" -o "$tmp"
exec sh "$tmp"
