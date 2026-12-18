#!/usr/bin/env sh
set -eu

if [ "${BUCK_ACCEPT_TERMS:-}" != "yes" ]; then
  cat <<'EOF' >&2
By installing buck-tui you agree to the Terms of Use:
  https://github.com/SYOP200/buck/blob/main/TERMS.md
You must not use buck for illegal activities.
SYOP200 and contributors are not responsible for damages or misuse.
EOF
  answer=
  if [ -r /dev/tty ]; then
    printf 'Type "I AGREE" to continue: ' > /dev/tty
    IFS= read -r answer < /dev/tty || true
  fi
  if [ "$answer" != "I AGREE" ]; then
    printf 'Installation cancelled. Set BUCK_ACCEPT_TERMS=yes for non-interactive installation after reviewing the terms.\n' >&2
    exit 1
  fi
fi

cat <<'EOF'
██████╗ ██╗   ██╗ ██████╗██╗  ██╗
██╔══██╗██║   ██║██╔════╝██║ ██╔╝
██████╔╝██║   ██║██║     █████╔╝
██╔══██╗██║   ██║██║     ██╔═██╗
██████╔╝╚██████╔╝╚██████╗██║  ██╗
╚═════╝  ╚═════╝  ╚═════╝╚═╝  ╚═╝
EOF
printf '                 buck-tui\n\n'

REPO="${BUCK_REPO:-SYOP200/buck}"
PREFIX="${BUCK_PREFIX:-$HOME/.local}"
case "$(uname -s)" in
  Darwin) os=macos ;;
  Linux) os=linux ;;
  *) printf 'Unsupported platform. Use install-windows.ps1 on Windows.\n' >&2; exit 1 ;;
esac
case "$(uname -m)" in
  x86_64|amd64) arch=x86_64 ;;
  arm64|aarch64) arch=arm64 ;;
  *) printf 'Unsupported architecture.\n' >&2; exit 1 ;;
esac

mkdir -p "$PREFIX/bin"
asset="buck-tui-${os}-${arch}"
tmp="${TMPDIR:-/tmp}/buck-tui.$$"
release_api="https://api.github.com/repos/${REPO}/releases/latest"
asset_url=
checksum_url=
if command -v curl >/dev/null 2>&1; then
  release_json="${TMPDIR:-/tmp}/buck-release.$$"
  if curl -fsSL -H "Accept: application/vnd.github+json" "$release_api" -o "$release_json" && command -v python3 >/dev/null 2>&1; then
    urls="$(python3 - "$release_json" "$asset" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as handle:
    release = json.load(handle)
name = sys.argv[2]
asset_url = ""
checksum_url = ""
for item in release.get("assets", []):
    if item.get("name") == name:
        asset_url = item["browser_download_url"]
    if item.get("name") == name + ".sha256":
        checksum_url = item["browser_download_url"]
print(asset_url)
print(checksum_url)
PY
)"
    asset_url="$(printf '%s\n' "$urls" | sed -n '1p')"
    checksum_url="$(printf '%s\n' "$urls" | sed -n '2p')"
  fi
fi
url="${asset_url:-https://github.com/${REPO}/releases/latest/download/${asset}}"
if command -v curl >/dev/null 2>&1 && curl -fsSL "$url" -o "$tmp"; then
  if [ -z "$checksum_url" ]; then checksum_url="https://github.com/${REPO}/releases/latest/download/${asset}.sha256"; fi
  if ! curl -fsSL "$checksum_url" -o "${tmp}.sha256"; then
    printf 'Release checksum unavailable.\n' >&2
    exit 1
  fi
  if ! python3 - "${tmp}" "${tmp}.sha256" "$asset" <<'PY'
import hashlib
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
checksum_file = pathlib.Path(sys.argv[2]).read_text().split()
expected = checksum_file[0].lower()
actual = hashlib.sha256(path.read_bytes()).hexdigest()
if actual != expected:
    raise SystemExit("Checksum verification failed")
PY
  then
    printf 'Release checksum verification failed.\n' >&2
    exit 1
  fi
  chmod 755 "$tmp"
  mv "$tmp" "$PREFIX/bin/bck"
  ln -sf bck "$PREFIX/bin/buck-tui"
elif command -v python3 >/dev/null 2>&1; then
  python3 -m pip install --user --upgrade buck-tui
  if [ -x "$HOME/.local/bin/bck" ]; then :; fi
else
  printf 'curl or python3 is required.\n' >&2
  exit 1
fi

printf 'buck-tui installed.\nRun: bck\n'
case ":$PATH:" in *":$PREFIX/bin:"*) ;; *) printf 'Add %s/bin to PATH.\n' "$PREFIX" >&2 ;; esac
