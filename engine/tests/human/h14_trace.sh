#!/bin/sh
# Usage from the repo root: sh engine/tests/human/h14_trace.sh path/to/lead/footwork
set -eu
engine=$PWD/engine
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for trial in original port short long; do
  p=$tmp/$trial
  mkdir -p "$p/results"
  cp "$1/lab.cpp" "$1/run.sh" "$p/"
  if [ "$trial" = original ]; then
    cp "$1/footwork.hpp" "$p/"
  else
    cp "$engine/include/cx/footwork.hpp" "$p/"
  fi
  case "$trial" in
    short) sed -i 's/quick=.155, long_step=.230/quick=.135, long_step=.210/;s/inside=.58/inside=.68/' "$p/footwork.hpp" ;;
    long) sed -i 's/quick=.155, long_step=.230/quick=.175, long_step=.250/;s/inside=.58/inside=.48/' "$p/footwork.hpp" ;;
  esac
  # Only original and port use the original lab's reference assertions.
  ENGINE=$engine sh "$p/run.sh" >"$p/log" || { case "$trial" in original|port) cat "$p/log";exit 1;;esac; }
  echo "$trial"
  cat "$p/results/sweep.txt"
done
cmp "$tmp/original/results/traces.csv" "$tmp/port/results/traces.csv"
sha256sum "$tmp/port/results/traces.csv"
