#!/usr/bin/env bash
# Each task runs on a single build with its own rules.
set -euo pipefail
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48
exe=$1 task=$2 out=$3
run() {
  local dir=$out/$task/$1-$2
  mkdir -p "$dir"
  CX_FRESH=$2 "$exe" engine/rules/section13.txt engine/rules/epv-v2.txt "$dir" ladder "$1" >"$dir/log"
  find "$dir" -type f ! -name plays.csv ! -name thrown.csv ! -name leads.csv ! -name live_catch.csv ! -name path.csv ! -name terms.csv ! -name receivers.csv ! -name bumps.csv ! -name signals10.csv ! -name routes.csv ! -name responses.csv ! -name paired.csv -delete
}
case $task in
  old*|train*|live*)
    case $task in
      old*) n=$((1020000+1500000*(${task#old}/2)+50000*(${task#old}%2)));;
      train*) n=$((6400000+50000*${task#train}));;
      live*) n=$((15500000+50000*${task#live}));;
    esac
    for ((i=0;i<5;i++));do CX_H8_TRACE=1 CX_LIVE=1 run PL2 $((n+i*10000));done;;
  tackle) run TL1 920000;run TL1 1020000;run TL2S 1700000;;
  lead) for n in 320000 330000;do run PL2 "$n";done;;
  ref*) for ((i=0;i<4;i++));do run PL1 $((920000+200000*${task#ref}+10000*i));done;;
  pl*) for ((i=0;i<4;i++));do CX_H8_TRACE=1 run PL1 $((12400000+40000*${task#pl}+10000*i));done;;
  duo) for n in 16250000 16260000;do run PL2 "$n";done;;
  regs) run TL1 12700000;run TL2S 12700000;run T2 12700000;run solo 0;;
  cal) CX_CALIBRATION=1 run PL1 12800000;;
  *) exit 2;;
esac
