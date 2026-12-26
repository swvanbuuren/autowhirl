#!/usr/bin/env bash
# Check the toolchain (pinned by mise) and the host packages mise cannot
# install. Prints an apt line for the optional ones; never runs sudo.
set -u

status=0
optional=()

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
# Needed only to show plots on a desktop (Qt wheels behind mlpyqtgraph).
for pkg in libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0; do
  if dpkg -s "$pkg" >/dev/null 2>&1; then
    ok "$pkg (plotting)"
  else
    printf '  optional %s (plotting only)\n' "$pkg"
    optional+=("$pkg")
  fi
done

if [ ${#optional[@]} -gt 0 ]; then
  printf '\nFor plotting on a desktop:\n  sudo apt install %s\n' "${optional[*]}"
fi
exit $status
