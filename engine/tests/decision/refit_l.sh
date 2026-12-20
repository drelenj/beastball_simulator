#!/usr/bin/env bash
# Run from root. All training rows come from this one build.
set -eu
bin=$(realpath "$1")
root=$(realpath -m "$2")
out=$(realpath -m "$3")
mkdir -p "$root" "$out"
cp engine/rules/{tackle-v1,epv-v1}.txt "$root/"
cp audit/native/cx/decisions/cx6k/g15/expectations-v1.txt "$root/"
prev=-
inputs=()
for ((i=10;;i++)); do
  dst=$root/r$i
  mkdir -p "$dst"
  CX_BATCH=$i CX_FAST_ONLY=1 "$bin" engine/rules/section13.txt "$root/epv-v1.txt" "$dst" plays >"$dst/out" 2>&1
  gzip -n "$dst"/*.csv
  inputs+=("$dst")
  python engine/tests/decision/expectations.py "$out/g$i" "$prev" "${inputs[@]}"
  prev=$out/g$i
  cp "$prev/expectations-v1.txt" "$root/"
  if ! grep -q False "$prev/fit.csv"; then break; fi
done
python engine/tests/decision/training_archive.py "$root" "$out/training"
