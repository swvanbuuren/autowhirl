#!/usr/bin/env bash
# Version and notes of the next release, from the commits since the last tag
# (rules in cliff.toml). With --publish, create the tag and GitHub release.
set -euo pipefail

version=$(git-cliff --bumped-version)
if git rev-parse --quiet --verify "refs/tags/$version" >/dev/null; then
  echo "Nothing to release since $version"
  exit 0
fi

notes=$(git-cliff --unreleased --bump --strip all)
printf 'Next release: %s\n\n%s\n' "$version" "$notes"
[ "${1:-}" = --publish ] || exit 0

if [ "${GITHUB_REF:-}" != refs/heads/main ]; then
  echo 'Releases are only published by CI on main' >&2
  exit 1
fi
gh release create "$version" --target "$(git rev-parse HEAD)" \
  --title "$version" --notes "$notes"
