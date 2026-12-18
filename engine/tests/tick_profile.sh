#!/usr/bin/env bash
# From repository root, pass an empty output directory and an available CPU id.
set -euo pipefail
root=$(realpath -m "$1")
cpu=$2
for variant in base post; do
  dir=$root/$variant
  mkdir -p "$dir"
  if [[ $variant == base ]]; then
    git archive 538d70f2 engine | tar -x -C "$dir"
  else
    cp -r engine "$dir/"
  fi
  # Select one scene per process. No change inside the timed loop.
  sed -i 's/for (bool crowd : {false, true})/for (bool crowd : {std::getenv("CROWD")!=nullptr})/' "$dir/engine/tests/contact/moving.cpp"
  cmake -S "$dir/engine" -B "$dir/prof" -DCMAKE_CXX_FLAGS=-pg -DCMAKE_BUILD_TYPE=Release
  cmake --build "$dir/prof" -j2 --target cx_shared
  for f in spread crowd; do
    unset CROWD
    if [[ $f == crowd ]]; then export CROWD=1; fi
    GMON_OUT_PREFIX="$dir/$f.gmon" taskset -c "$cpu" "$dir/prof/cx_shared" engine/rules/section13.txt "$dir/report" 3
    cmp "$dir/report/$f.csv" "audit/native/cx/contact/moving/$f.csv"
    gprof -p -b "$dir/prof/cx_shared" "$dir/$f.gmon".* >"$dir/$f.txt"
  done
done
