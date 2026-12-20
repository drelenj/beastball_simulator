#!/usr/bin/env bash
# Instrument only the first 1.5 seconds of 1275a61e. Use an empty scratch directory.
set -eu
root=$(realpath -m "$1")
mkdir -p "$root"
test ! -e "$root/engine"
git archive 1275a61e engine | tar -xC "$root"
python engine/tests/decision/observe_j.py "$root"
(
  cd "$root"
  cmake -S engine -B b -DCMAKE_BUILD_TYPE=Release
  cmake --build b --target cx_decide -j2
  for i in {0..9}; do
    d=$PWD/r$i
    CX_BATCH=$i CX_LOG=$d CX_FAST_ONLY=1 b/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt "$d" plays
    for ext in step price log; do
      cat "$d"/*."$ext" | gzip -n > "$d/$ext.gz"
      rm "$d"/*."$ext"
    done
  done
)
python engine/tests/decision/flight_review.py baseline "$root" "$2"
