#!/usr/bin/env sh
set -eu
tmp="${TMPDIR:-/tmp}/buck-install.$$"
curl -fsSL "${BUCK_INSTALLER_URL:-https://raw.githubusercontent.com/SYOP200/buck/main/scripts/install.sh}" -o "$tmp"
sh "$tmp"
