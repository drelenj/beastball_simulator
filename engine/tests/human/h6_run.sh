#!/usr/bin/env bash
# Run from the repository root. Binaries, output, then one or more drill names.
set -eu
bin=$1
out=$2
shift 2
mkdir -p "$out"
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv
export CX_H4=1 CX_EVEN_ONLY=1 CX_REPS=48
for rung in "$@"; do
  offset=80000
  unset CX_CALIBRATION CX_REPLAY CX_CLIP_LIMIT
  case "$rung" in
    dodge) offset=90000 ;;
    T2) offset=81000 ;;
    PL1) offset=73000; export CX_CALIBRATION=1 ;;
    solo) offset=0 ;;
  esac
  if [[ ${CLIPS:-0} == 1 && "$rung" =~ ^(dodge|TL2S?)$ ]]; then
    export CX_REPLAY="$out/clips/$rung" CX_CLIP_LIMIT=$((offset+30))
    mkdir -p "$CX_REPLAY"
  fi
  CX_FRESH=$offset "$bin/cx_decide" engine/rules/section13.txt engine/rules/epv-v2.txt \
    "$out/$rung" ladder "$rung" > "$out/$rung.log"
done
