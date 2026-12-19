#!/usr/bin/env bash
# From the repository root. GCC only. Provide a fresh build directory.
# The training plays supply compiler branch profiles, never model input.
set -euo pipefail
root=${1:?supply an unused directory}
mkdir "$root"
root=$(cd "$root" && pwd)
export CXX=${CXX:-g++}
for mode in generate use
do
  flags="-march=native -fno-plt -mprefer-vector-width=512 -fno-math-errno -fno-semantic-interposition -fprofile-$mode=$root/profiles"
  cmake -S engine -B "$root/obj" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON -DCMAKE_CXX_FLAGS="$flags"
  cmake --build "$root/obj" --target cx_decide --parallel 1
  play(){
    CX_FAST_ONLY=1 taskset -c "${CPU:-2}" "$root/obj/cx_decide" \
      engine/rules/section13.txt engine/rules/epv-v1.txt "$root/output" plays "$@"
  }
  if [[ $mode == generate ]]; then
    play 3
    play 27
  else
    play
    cmp "$root/output/plays.csv" audit/native/cx/decisions/plays.csv
    cmp "$root/output/predictions.csv" audit/native/cx/decisions/predictions.csv
    cat "$root/output/cost.csv"
  fi
done
