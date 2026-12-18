#!/usr/bin/env sh
set -eu
if command -v apt-get >/dev/null 2>&1; then
  exec sh "$(dirname "$0")/install.sh"
elif command -v pacman >/dev/null 2>&1; then
  exec sh "$(dirname "$0")/install.sh"
elif command -v dnf >/dev/null 2>&1; then
  exec sh "$(dirname "$0")/install.sh"
else
  printf 'Unsupported Linux distribution.\n' >&2
  exit 1
fi
