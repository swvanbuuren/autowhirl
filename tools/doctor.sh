#!/usr/bin/env bash
# Check the toolchain (pinned by mise) and the host packages mise cannot
# install. Prints an apt line for missing ones; never runs sudo.
set -u

status=0
missing=()

ok() { printf '  ok       %s\n' "$*"; }
bad() { printf '  MISSING  %s\n' "$*"; status=1; }

echo 'Platform'
if [ -r /etc/os-release ] && grep -q -E '^ID(_LIKE)?=.*debian' /etc/os-release \
  && [ "$(uname -m)" = x86_64 ]; then
  # shellcheck source=/dev/null
  ok "$(. /etc/os-release && echo "$PRETTY_NAME") on x86_64"
else
  bad 'Debian-based Linux on x86_64 is required'
fi

echo 'Tools pinned by mise'
for tool in g++ gfortran cmake ninja uv; do
  path=$(command -v "$tool" 2>/dev/null)
  case "$path" in
    */mise/installs/*) ok "$tool  $("$tool" --version | head -n 1)" ;;
    '') bad "$tool: run 'mise install'" ;;
    *) bad "$tool resolves to $path, not to mise: run tasks with 'mise run'" ;;
  esac
done

echo 'Host packages'
# Loaded by Qt (the wheels behind mlpyqtgraph). Newer releases add "t64" to
# some names; apt accepts the old name everywhere.
installed() { dpkg -s "$1" >/dev/null 2>&1 || dpkg -s "$1t64" >/dev/null 2>&1; }
for pkg in libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3 \
  libglib2.0-0; do
  if installed "$pkg"; then ok "$pkg"; else bad "$pkg"; missing+=("$pkg"); fi
done
for pkg in libxkbcommon-x11-0 libxcb-cursor0; do
  if installed "$pkg"; then
    ok "$pkg (plots on screen)"
  else
    printf '  optional %s (plots on screen)\n' "$pkg"
    missing+=("$pkg")
  fi
done

if [ ${#missing[@]} -gt 0 ]; then
  printf '\nTo install them:\n  sudo apt install %s\n' "${missing[*]}"
fi
exit $status
