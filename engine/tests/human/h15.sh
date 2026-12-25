set -eu
if (($#==0));then
  if [[ $BANK == train ]];then
    for x in called-a called-c real-a real-c jog-c live-x;do echo "$x";done
    exit
  fi
  if [[ $BANK == before ]];then
    echo step; echo marking; echo receivers; echo meet; echo timetable
  fi
  echo real; echo jog
  case $TASK in
    0) echo pl1;; 1) echo cal;; 2) echo duo;; 3) echo solo;; 4) echo t2;;
    5) echo tl;; 6) echo pair;;
  esac
  exit
fi
export CX_FAST_ONLY=1 CX_H4=1 CX_EVEN_ONLY=1 CX_REPS=48 CX_GRID=audit/native/cx/human/grid.csv CX_FRESH=$((105000000+TASK*100000)) CX_GROUPS=3
d=results/$BANK/$1/$TASK
mkdir -p "$d"
test=PL3
case $1 in
  pl1) test=PL1;; cal) test=PL1;export CX_CALIBRATION=1;;
  duo) test=PL2;; solo) test=solo;; t2) test=T2;; tl) test=TL1;; pair) test=TL2S;;
  *-*) export CX_FRESH=$((100000000+TASK*100000)) CX_PLAN=${1: -1} CX_PLAY_ON=1
       case $1 in called*) export CX_CARDS=real CX_COVER=1;;real*) export CX_CARDS=real;;live-x) test=PL2;export CX_LIVE=1;;esac;;
  *) export CX_PLAN=c CX_PLAY_ON=1
     if [[ $1 != jog ]];then export CX_CARDS=real CX_COVER=1;fi
     if [[ $1 != jog && $1 != real ]];then
       export CX_OUTDIG=1 CX_FRESH=$((91000000+TASK/6*1000000+TASK%6*100000))
       case $1 in
        marking) export CX_STEPS_B=1;;
        receivers) export CX_STEPS_A=1;;
        meet) export CX_FREE_MEET=1;;
        timetable) export CX_CONTINUOUS=1;;
       esac
     fi
     if [[ $BANK == before && $1 == real ]];then export CX_PLANTS=1;fi;;
esac
build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$d" ladder "$test" >"$d/log"
find "$d" -type f ! -name plays.csv ! -name training.csv ! -name responses.csv ! -name caught.csv ! -name thrown.csv ! -name plants.csv ! -name windows.csv ! -name route.csv ! -name value.csv ! -name live_catch.csv ! -name spots.csv ! -name log -delete
