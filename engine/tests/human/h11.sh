#!/usr/bin/env bash
set -euo pipefail
if (($#==1)); then
  if [[ $BANK == leave ]];then
    for i in {0..4};do
      start=$((TASK<8 ? 15500000+50000*TASK : 21000000+50000*(TASK-8)))
      echo "$1 PL2 $((start+10000*i)) live"
    done
  fi
  exit
fi
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48 CX_FRESH=$3
dir="../results/${1#exe-}/$4/$2-$3"
mkdir -p "$dir"
case $4 in
  live) export CX_LIVE=1;;
esac
./build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$dir" ladder "$2" >"$dir/log"
find "$dir" -type f ! -name plays.csv ! -name thrown.csv ! -name leads.csv ! -name paired.csv ! -name windows.csv ! -name progress.csv ! -name shadows.csv ! -name responses.csv ! -name live_catch.csv -delete
