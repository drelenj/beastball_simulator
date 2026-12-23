#!/bin/bash
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1
: "${W:?Set W to the absolute parent of the build and results directories}"
set -e
exe=$W/$1/cx_decide; dir=$W/$2; mkdir -p $dir
export CX_H4=1 CX_REPS=48 
for g in ${@:3};do
unset CX_CALIBRATION CX_REPLAY CX_CLIP_LIMIT
case $g in
 prior) seeds="200000 210000 240000 250000";r=PL1;;
 pl) seeds="320000 330000 340000 350000";r=PL1;;
 pl2) seeds="320000 330000 340000 350000";r=PL2;;
 cal) seeds="380000";r=PL1;export CX_CALIBRATION=1;;
 TL1|T2) r=$g; seeds=410000;;
 solo) r=solo;seeds=0;;
esac
for i in $seeds; do
out=$dir/$g$i
if [[ ${CLIPS:-} && ( $g = pl || $g = pl2 ) && $i = 320000 ]];then export CX_REPLAY=$out/clips;mkdir -p $CX_REPLAY;else unset CX_REPLAY; fi
CX_FRESH=$i $exe engine/rules/section13.txt engine/rules/epv-v2.txt $out ladder $r >$out.log 2>&1 || { tail $out.log;exit 1; }
tail -1 $out.log
done
done
