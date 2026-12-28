#!/usr/bin/env bash
# Time the kernels against plain loops, and report how long they take to
# compile and how large they are. Run it on an idle computer.
set -euo pipefail

"$BUILD_DIR/cpp/tests/tests" '[.benchmark]' --benchmark-samples 50

object=$(find "$BUILD_DIR/cpp/tests/CMakeFiles/kernels.dir" -name '*.o')
echo 'Code size of the kernels in bytes:'
"$(g++ -print-prog-name=nm)" --print-size --size-sort --radix=d --demangle \
  "$object" | awk '$3 ~ /[TtW]/ { size = $2; $1 = $2 = $3 = ""; print size + 0, $0 }' \
  | cut -c 1-100
rm "$object"
echo 'Time to compile them:'
time cmake --build "$BUILD_DIR" --target kernels > /dev/null
