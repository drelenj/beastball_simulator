set -eu
if (($#==0));then
  if [[ $BANK == clean ]];then
    echo nofake PL3
    case $TASK in
      0) echo pl1 PL1;;
      1) echo cal PL1;;
      2) echo duo PL2;;
      7) echo carrier TL1;;
      8) echo defence TL1;;
      9) echo carrier2 TL2S;;
      10) echo defence2 TL2S;;
    esac
    echo jog PL3
    exit
  fi
  for t in a c;do echo "$t PL3";done
  if [[ $BANK == old ]];then for t in park chase single;do echo "$t PL3";done;fi
  if [[ $BANK != pace ]];then
    case $TASK in
      0) echo pl1 PL1;;
      1) echo cal PL1;;
      2) echo duo PL2;;
      3) echo solo solo;;
      4) echo t2 T2;;
      5) echo tl TL1;;
      6) echo pair TL2S;;
    esac
    echo jog PL3
    if [[ $BANK == final ]];then
      echo nofake PL3
      echo g PL3
      case $TASK in
        7) echo carrier TL1;;
        8) echo defence TL1;;
        9) echo carrier2 TL2S;;
        10) echo defence2 TL2S;;
      esac
    fi
  fi
  exit
fi
export CX_FAST_ONLY=1 CX_H4=1 CX_EVEN_ONLY=1 CX_REPS=48 CX_GRID=audit/native/cx/human/grid.csv CX_FRESH=$((85000000+TASK*100000)) CX_GROUPS=3
d=results/$BANK/$1/$TASK
mkdir -p "$d"
if [[ $2 == PL3 ]];then
 export CX_PLAN=c CX_PLAY_ON=1
 if [[ $1 != jog ]];then export CX_CARDS=real CX_COVER=1;fi
 case $1 in
 a) export CX_PLAN=a;;
 nofake) export CX_NO_SELL=1;;
 g) export CX_PLAN=g;;
 park) export CX_CARD0=1 CX_PARK=1;;
 chase) export CX_CARD0=1 CX_NO_WINDOW=1;;
 single) export CX_CARD0=1 CX_SINGLE=1;;
 esac
fi
case $1 in
 carrier*) export CX_STEPS_A=1; dseed=5;;
 defence*) export CX_STEPS_B=1; dseed=5;;
esac
if [[ $TASK -ge 7 && -n ${dseed:-} ]];then
 [[ $2 == TL2S ]] && dseed=6
 export CX_FRESH=$((85000000+dseed*100000))
fi
if [[ $BANK == clean ]];then
  case $1 in pl1|duo|cal|jog) export CX_STEPS_B=1;;esac
fi
if [[ $1 == cal ]];then export CX_CALIBRATION=1;fi
build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$d" ladder "$2" >"$d/log"
find "$d" -type f ! -name plays.csv ! -name offers.csv ! -name training.csv ! -name caught.csv ! -name thrown.csv ! -name spots.csv ! -name progress.csv ! -name windows.csv ! -name live_catch.csv ! -name route.csv ! -name value.csv ! -name log -delete
