#!/usr/bin/env bash
# Run from the repository root with an empty output folder. Use the same
# observer and severity ledger on both motors. No checkout is changed.
set -euo pipefail
out=$(realpath -m "${1:?output folder}")
mkdir -p "$out"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R engine "$work/engine"
git show 92c08a01:engine/src/specialists.cpp >"$work/engine/src/specialists.cpp"
for mode in old current; do
  src=engine
  if [[ "$mode" = old ]]; then src="$work/engine"; fi
  dir="$work/$mode"
  cmake -S "$src" -B "$dir" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$dir" --target cx_decide --parallel 2
  run=("$dir/cx_decide" engine/rules/section13.txt engine/rules/epv-v1.txt)
  grid=audit/native/cx/decisions/cx6i/grid.csv
  if [[ "$mode" = old ]]; then
    CX_FAST_ONLY=1 CX_OVERLAP=1 "${run[@]}" "$out/old" plays
    CX_FAST_ONLY=1 "${run[@]}" "$out/reposition" plays
    CX_FAST_ONLY=1 CX_GRID=$grid "${run[@]}" "$out/baselinegrid" p1
  else
    "${run[@]}" "$out/proof"
    CX_FAST_ONLY=1 CX_GRID=$grid "${run[@]}" "$out/fullgrid" p1
    python engine/tests/decision/check_layers.py "$out/fullgrid"
    for i in {0..9}; do
      CX_FAST_ONLY=1 CX_BATCH=$i "${run[@]}" "$out/r$i" plays
    done
  fi
done
mkdir -p "$out/report"
python engine/tests/decision/layers.py "$out" "$out/report"
python engine/tests/decision/report.py "$out/proof" --gate
