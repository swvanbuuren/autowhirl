#!/usr/bin/env bash
# Reject C++ constructs that the safety rules of this project forbid and the
# compiler accepts (.claude/skills/cpp-standards/SKILL.md).
#
# Usage: tools/check_cpp.sh <file>...
set -u

forbidden='indeterminate|reinterpret_cast|const_cast|\bmalloc\(|\bfree\('
forbidden+='|= *new\b|\bdelete(\[\])? +\w+;|# *pragma GCC|fast-math|fanalyzer'
# A definition of a number or array without initializer.
type='(double|float|int|bool|T|L|E|std::size_t|std::array<.*>|(bearings::)?(Vector|Matrix)<T>)'
uninitialized="^ *$type \w+(\[[^]]*\])?(, \w+)*;"

if grep -nHE "$forbidden|$uninitialized" "$@"; then
  echo 'Forbidden: initialize each variable where it is defined, and use no' \
    'unsafe casts, manual memory or suppressed warnings.' >&2
  exit 1
fi
