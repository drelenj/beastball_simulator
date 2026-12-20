#!/usr/bin/env bash
# Inputs: root of a clean ee789114 source checkout, output area, and
# the completed full CX-6L grid (the latter includes its FH observer).
# Run from the CX-6L repo root. The stage and price summaries are regenerated in the evidence folder.
set -euo pipefail
root=$PWD
k=$(realpath "$1")
mkdir -p "$2"
lab=$(realpath "$2")
grid=$(realpath "$3")
D=$root/audit/native/cx/decisions/cx6l
for version in k diag final;do
  src="$lab/$version-src"
  mkdir "$src"
  if test "$version" = k; then
    cp -r "$k/engine" "$src/"
    # Only lab instrumentation. CX-6K itself launches the benchmark throws.
    cp engine/tests/decision/{passing.cpp,floating.hpp,quote.hpp} "$src/engine/tests/decision/"
  else
    cp -r engine "$src/"
    if test "$version" = diag;then
      (cd "$src" && git apply "$D/diagnosis/free_motion.patch")
      cp "$D/diagnosis/expectations-v1.txt" "$src/engine/rules/"
    fi
  fi
  cmake -S "$src/engine" -B "$src/build" -DCMAKE_BUILD_TYPE=Release -DCX_PYTHON=OFF
  cmake --build "$src/build" --target cx_decide --parallel 2
  run=("$src/build/cx_decide" "$src/engine/rules/section13.txt" "$src/engine/rules/epv-v1.txt")
  export CX_GRID="$D/../cx6j/grid.csv" CX_FAST_ONLY=1
  if test "$version" != final;then
    "${run[@]}" "$lab/$version" p1
  else
    CX_FH_BANK="$D/cx6k_releases.csv" "${run[@]}" "$lab/locked" p1
    python engine/tests/decision/check_layers.py "$grid" "$lab/locked"
  fi
  CX_PRICES_ONLY=1 "${run[@]}" "$lab/$version-prices" p1
  gzip -n "$lab/$version-prices/offers.csv"
  if test "$version" = k;then
    cmp "$D/cx6k_releases.csv" "$lab/k/launch_bank.csv"
  else
    CX_PRICES_ONLY=1 CX_QUOTES="$D/cx6k_commands.csv" "${run[@]}" "$lab/$version-quote" p1
    cp "$lab/$version-quote/quote.csv" "$lab/$version-prices/"
  fi
done
python engine/tests/decision/lead_review.py stages "$lab/k" "$lab/locked" "$lab/diag" "$grid" "$D"
python engine/tests/decision/lead_review.py prices "$lab" "$D"
