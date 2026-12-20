#!/usr/bin/env bash
# Run from repository root. Supply the Release executable, scratch directory,
# and evidence directory. The 420-play reduction needs no motor-step logs.
set -eu
exe=$1
root=$2
out=$3
dir=engine/tests/decision
args=(engine/rules/section13.txt engine/rules/epv-v1.txt)
mkdir -p "$root" "$out"
export CX_FAST_ONLY=1
batch() {
  local i dest
  for i in $(seq "$1" "$2"); do
    dest=$root/r$i
    mkdir -p "$dest"
    CX_BATCH=$i "$exe" "${args[@]}" "$dest" plays >"$dest/out" 2>&1
    gzip -1n "$dest"/*.csv
    echo "completed $i"
  done
}
case ${4:-all} in
  data) batch "${5:-0}" "${6:-9}"; exit ;;
  all) batch 0 4 &
       pid=$!
       batch 5 9
       wait "$pid" ;;
  report) ;;
  PL1|TL1|PL2|TL2)
    export CX_GRID=audit/native/cx/decisions/cx6j/grid.csv
    mkdir -p "$root/$4"
    "$exe" "${args[@]}" "$root/$4" ladder "$4"
    python "$dir/ladder.py" "$root/$4" "$out" "$4" "$exe"
    exit ;;
  *) exit 2 ;;
esac
python "$dir/league_report.py" "$root" "$out"
python "$dir/export_play.py" "$exe" "$root" "$out/replays"
python "$dir/flight_review.py" scan "$out/replays" "$out"
PYTHONPATH=$dir python -c 'from verify_clips import *; audit(Path(sys.argv[1]),subset=True)' "$out"
