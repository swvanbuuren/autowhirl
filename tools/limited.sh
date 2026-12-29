#!/usr/bin/env bash
# Run a command such that it cannot exhaust the memory of the computer.
#
# Usage: tools/limited.sh <command> [argument...]
#
# All commands that run this way share 60% of the memory and use no swap. If
# they need more, the kernel ends the largest of them, instead of the computer
# freezing. mise.toml runs every task through this script.
set -u

if ! systemctl --user set-property --runtime autowhirl.slice \
  MemoryMax=60% MemorySwapMax=0 2>/dev/null; then
  # No systemd session, as in CI, where the computer is discarded afterwards.
  exec "$@"
fi

systemd-run --user --scope --quiet --collect --slice=autowhirl.slice -- "$@"
status=$?
if [ $status -eq 137 ] || [ $status -eq 143 ]; then
  echo "Killed: perhaps the tasks needed more than 60% of the memory." >&2
fi
exit $status
