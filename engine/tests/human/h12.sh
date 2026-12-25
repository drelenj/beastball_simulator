#!/usr/bin/env bash
set -euo pipefail
if (($#==0));then
  n=$((40000000+TASK*100000))
  if [[ $BANK == fit ]];then
    n=$((35000000+TASK*100000))
    for s in "$n" "$((n+10000))";do
      echo "real c $s"
      echo "live x $s"
    done
    echo "jog c $n"
    exit 0
  fi
  for s in "$n" "$((n+10000))";do
    if [[ $BANK == base ]];then echo "real a $s"; fi
    echo "real c $s"
    echo "live x $s"
  done
  echo "jog c $n"
  if ((TASK<10));then
    echo "level c $n"
    echo "drop c $n"
    if [[ $BANK == base ]];then echo "lead c $((32000000+TASK*10000))";fi
    if [[ $BANK == eval ]];then
      echo "real d $n";echo "real e $n"
      echo "real g $n"
    fi
  fi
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
case $1 in
  lead|level|drop|real|jog)
    export CX_PLAN=$2 CX_GROUPS=3
    if [[ $1 != jog ]];then export CX_CARDS=real;fi
    if [[ $1 != real && $1 != jog ]];then export CX_ALIGN=$1;fi;;
  live) export CX_LIVE=1; rung=PL2;;
  cal) export CX_CALIBRATION=1; rung=PL1;;
  single) rung=PL1;;
  duo) rung=PL2;;
  *) rung=$1;;
esac
./build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$dir" ladder "$rung" >"$dir/log"
if [[ $1 != real || $2 == a || $BANK == fit ]];then rm -f "$dir/feet.csv";fi
find "$dir" -type f ! -name plays.csv ! -name thrown.csv ! -name feet.csv ! -name route.csv ! -name over_shoulder.csv ! -name value.csv ! -name timetable.csv ! -name windows.csv ! -name progress.csv ! -name shadows.csv ! -name log ! -name training.csv ! -name responses.csv ! -name live_catch.csv -delete
