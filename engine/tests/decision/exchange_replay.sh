#!/usr/bin/env bash
# Rebuild matched observers from a full clone. Keep all measurement
# interventions in temporary source trees, never in a player's view.
set -euo pipefail
mkdir -p "${1:?output directory}"
out=$(cd "$1" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for run in baseline rise warning continuation single combined; do
  rev=5961b66d
  case "$run" in
    baseline) rev=6034b302 ;;
    rise) rev=5525bdba ;;
    warning) rev=8e6c51e4 ;;
  esac
  dir=$work/$run
  mkdir "$dir"
  git archive "$rev" engine | tar -xf - -C "$dir"
  case "$run" in
    continuation)
      sed -i 's/receiving_point(prediction, /prediction.forecast(/g' "$dir/engine/src/delivery.cpp" ;;
    single)
      sed -i '/void FlightRead::observe.* {$/a\  latest=v.memory.ball; return;' "$dir/engine/src/specialists.cpp" ;;
  esac
  cmake -S "$dir/engine" -B "$dir/build" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$dir/build" --target cx_decide --parallel 2
  args=("$dir/build/cx_decide" "$dir/engine/rules/section13.txt" "$dir/engine/rules/epv-v1.txt" "$out/$run")
  case "$run" in
    combined) "${args[@]}" ;;
    continuation) CX_FAST_ONLY=1 "${args[@]}" p1 ;;
    *) CX_FAST_ONLY=1 "${args[@]}" plays ;;
  esac
done
mkdir -p "$out/cx6d"
cp audit/native/cx/decisions/cx6d/shot_audit.csv "$out/cx6d"
python3 engine/tests/decision/exchange_report.py "$out"/{baseline,rise,warning,continuation,single,combined,cx6e}
