#!/usr/bin/env bash
set -euo pipefail
if (($#==1)); then
  if [[ $BANK == leave ]];then
    for i in {0..4};do
      start=$((TASK<8 ? 15500000+50000*TASK : 21000000+50000*(TASK-8)))
      echo "$1 PL2 $((start+10000*i)) live"
    done
  elif [[ $BANK == fit ]];then
    for i in {0..3};do echo "$1 PL3 $((24000000+40000*TASK+10000*i)) c";done
  elif [[ $BANK == bands ]];then
    for i in {0..9};do
      n=$((27000000+100000*TASK+10000*i))
      echo "$1 PL2 $n broken"
      if [[ $i -lt 3 ]];then echo "$1 PL2 $n live";fi
    done
  elif [[ $TASK -lt 10 ]];then
    for i in {0..3};do
      n=$((25000000+40000*TASK+10000*i))
      if [[ $1 == exe-front ]];then
        for a in a b c;do echo "$1 PL3 $n $a";done
        if [[ $i == 0 ]];then
          for a in d e;do echo "$1 PL3 $n $a";done
        fi
      fi
      if [[ $i -lt 2 ]];then echo "$1 PL2 $n live";fi
      if [[ $i == 3 ]];then echo "$1 PL2 $n broken";fi
    done
  else
    case $TASK in
      10) for n in {0..3};do echo "$1 PL1 $((26000000+10000*n)) single";done;;
      11) for n in 26500000 26510000;do echo "$1 PL2 $n duo";done;;
      12) echo "$1 PL1 26700000 cal";;
      13) echo "$1 TL1 26900000 regs";echo "$1 T2 26900000 regs";;
      14) echo "$1 TL2S 26900000 regs";;
      15) echo "$1 solo 0 regs";;
    esac
  fi
  exit
fi
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48 CX_FRESH=$3
dir="../results/${1#exe-}/$4/$2-$3"
mkdir -p "$dir"
case $4 in
  live) export CX_LIVE=1;;
  broken) export CX_LIVE=1 CX_BROKEN=1;;
  cal) export CX_CALIBRATION=1;;
  [abcde]) export CX_PLAN=$4 CX_GROUPS=3;;
esac
./build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$dir" ladder "$2" >"$dir/log"
if [[ $BANK == bands ]];then
  find "$dir" -type f ! -name plays.csv ! -name thrown.csv -delete
  exit
fi
find "$dir" -type f ! -name plays.csv ! -name thrown.csv ! -name leads.csv ! -name paired.csv ! -name windows.csv ! -name progress.csv ! -name shadows.csv ! -name log ! -name training.csv ! -name responses.csv ! -name live_catch.csv -delete
