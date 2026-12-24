#!/bin/bash
# Usage W=/absolute/buildroot bash engine/tests/human/h8_run.sh bin tag [sets...]
set -eu
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48
exe=$W/$1/cx_decide
dir=$W/$2
mkdir -p "$dir"
shift 2
for g in "$@"; do
 unset CX_CALIBRATION CX_REPLAY CX_LIVE CX_COUNTERFACTUAL CX_PAIR
 r=PL1
 case $g in
  lead) seeds="720000 730000 740000 750000";;
  fit) seeds="600000 610000 620000 630000 640000 650000 660000 670000";;
  dev) seeds="320000 330000";;
  gate) seeds="820000 830000 840000 850000";;
  pl2) seeds="320000 330000";r=PL2;;
  live) seeds="320000 330000";r=PL2;export CX_LIVE=1;;
  cal) seeds=380000;export CX_CALIBRATION=1;;
  fresh) seeds=880000;export CX_CALIBRATION=1;;
  TL1|TL2S|T2) r=$g;seeds=410000;;
  new*) r=${g#new};seeds=860000;;
  solo) r=solo;seeds=0;;
  *) exit 2;;
 esac
 for i in $seeds; do
   out=$dir/$g$i
   CX_FRESH=$i "$exe" engine/rules/section13.txt engine/rules/epv-v2.txt "$out" ladder "$r" >"$out.log" 2>&1 || { tail "$out.log";exit 1; }
   echo "$out"; cut -d, -f7 "$out/plays.csv" |sort|uniq -c
 done
done
