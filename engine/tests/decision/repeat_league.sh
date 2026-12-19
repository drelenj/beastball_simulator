#!/usr/bin/env bash
# Run from repository root. Read-only with respect to pinned rules and evidence.
set -euo pipefail
bin=$(realpath "${1:?cx_decide binary}")
root=$(realpath -m "${2:?new work directory}")
tools=engine/tests/decision
mkdir -p "$root/report"
export CX_FAST_ONLY=1
run=("$bin" engine/rules/section13.txt engine/rules/epv-v1.txt)
CX_GRID=audit/native/cx/decisions/cx6j/grid.csv "${run[@]}" "$root/fullgrid" p1
python "$tools/check_layers.py" "$root/fullgrid"
PYTHONPATH="$tools" python -c 'from layers import lab, Path, sys; lab(*map(Path,sys.argv[1:]))' "$root/fullgrid" "$root/report"
for i in {0..9}; do
  CX_BATCH=$i "${run[@]}" "$root/r$i" plays
  gzip -1 "$root/r$i"/*.csv
done
python "$tools/league_report.py" "$root" "$root/report"
python "$tools/export_play.py" "$bin" "$root" "$root/report/replays"
