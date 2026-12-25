#!/usr/bin/env bash
set -euo pipefail
if (($#==0));then
  n=$((60000000+TASK*100000))
  if [[ $BANK == control ]];then
    echo "live x $n"
    echo "live x $((n+10000))"
    echo "jog c $n"
    if [[ $TASK == 14 || $TASK == 15 ]];then echo "duo x $n";fi
    exit 0
  fi
  if [[ $BANK == fit ]];then
    n=$((55000000+TASK*100000))
    for arm in a c;do echo "called $arm $n";echo "real $arm $n";done
    echo "live x $n"
    echo "jog c $n"
    exit 0
  fi
  for s in "$n" "$((n+10000))";do
    if [[ $BANK == old ]];then
      echo "frozen a $s"
    else
      echo "called a $s"
      echo "called c $s"
      echo "real a $s"; echo "real c $s"; echo "real d $s"; echo "called d $s"
    fi
    echo "live x $s"
  done
  echo "jog c $n"
  if [[ $BANK == eval ]];then echo "real g $n";fi
  case $TASK in
    10|11|12|13) echo "single x $n";;
    14|15) echo "duo x $n";;
    16) echo "cal x $n";;
    17) echo "TL1 x $n";echo "T2 x $n";;
    18) echo "TL2S x $n";;
    19) echo "solo x 0";;
  esac
  exit 0
fi
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48 CX_FRESH=$3
dir="results/$BANK/$1-$2/$3"
mkdir -p "$dir"
rung=PL3
prefix=.
case $1 in
  real|jog|called|frozen)
    export CX_PLAN=$2 CX_GROUPS=3 CX_PLAY_ON=1
    if [[ $1 != jog ]];then export CX_CARDS=real;fi
    if [[ $1 == called ]];then export CX_COVER=1;fi
    if [[ $1 == frozen ]];then prefix=frozen;fi;;
  live) export CX_LIVE=1; rung=PL2;;
  cal) export CX_CALIBRATION=1; rung=PL1;;
  single) rung=PL1;;
  duo) rung=PL2;;
  *) rung=$1;;
esac
"$prefix/build/cx_decide" "$prefix/engine/rules/section13.txt" "$prefix/engine/rules/epv-v2.txt" "$dir" ladder "$rung" >"$dir/log"
find "$dir" -type f ! -name plays.csv ! -name thrown.csv ! -name route.csv ! -name caught.csv ! -name spots.csv ! -name value.csv ! -name timetable.csv ! -name windows.csv ! -name progress.csv ! -name log ! -name training.csv ! -name responses.csv ! -name live_catch.csv ! -name progression.csv -delete
