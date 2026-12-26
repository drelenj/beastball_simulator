set -eu
if (($#==0));then
 echo jog; case $TASK in
   0) echo pl1;;1) echo cal;;2) echo duo;;3) echo solo;;4) echo t2;;5) echo tl;;6) echo pair;;7) echo tl;;8) echo duo;;9) echo pl1;;10) echo tl; echo duo;;11) echo tl; echo duo;;esac
 exit
fi
export CX_FAST_ONLY=1 CX_H4=1 CX_EVEN_ONLY=1 CX_REPS=48 CX_GRID=audit/native/cx/human/grid.csv CX_FRESH=$((180000000+TASK*100000)) CX_GROUPS=3
if (( TASK>=10 ));then export CX_FRESH=$((102000000+(TASK-10)*100000));fi
d=results/$BANK/$1/$TASK
mkdir -p "$d"
test=PL3
case $1 in
  pl1) test=PL1;; cal) test=PL1;export CX_CALIBRATION=1;;
  duo) test=PL2;; solo) test=solo;; t2) test=T2;; tl) test=TL1;; pair) test=TL2S;;
  *) export CX_PLAN=c CX_PLAY_ON=1
     if [[ $1 != jog ]];then export CX_CARDS=real CX_COVER=1;fi
esac
build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$d" ladder "$test" >"$d/log"
find "$d" -type f ! -name lost_grips.csv ! -name plays.csv ! -name arrival.csv ! -name caught.csv ! -name thrown.csv ! -name value.csv ! -name second.csv ! -name live16.csv ! -name loose.csv ! -name spots.csv ! -name log -delete
