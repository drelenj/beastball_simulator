#!/usr/bin/env bash
# One independent, compact group. Never changes checked-in inputs.
set -euo pipefail
exe=$1
tag=$2
task=$3
out=$4
export CX_FAST_ONLY=1 CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48
mkdir -p "$out/$task"
rules=$out/$task/rules
cp -r engine/rules "$rules"
if [[ $tag == H8 ]]; then
    git show f7a1f0918:engine/rules/section13.txt > "$rules/section13.txt"
else
    grep -qF "= .200 .197 .203 .45 .425 .475" "$rules/section13.txt"
fi
run(){
    local name=$1 rung=$2 offset=$3 dir=$out/$task/$1$3
    case $task in
        pl*|live*|cal|tl*) offset=$((offset + ${CX_BANK:-0}));;
    esac
    CX_FRESH=$offset "$exe" "$rules/section13.txt" "$rules/epv-v2.txt" "$dir" ladder "$rung" > "$dir.log"
    cut -d, -f7 "$dir/plays.csv"|sort|uniq -c
    # Retain release, movement and decision evidence, omit the large generic trace.
    find "$dir" -type f ! -name plays.csv ! -name leads.csv ! -name live_catch.csv ! -name responses.csv \
      ! -name sighting.csv ! -name path.csv ! -name routes.csv ! -name appointments.csv ! -name search.csv \
      ! -name thrown.csv ! -name paired.csv ! -name launches.csv ! -name spells.csv ! -name roles.csv ! -name commit.csv \
      ! -name cases.csv ! -name impacts.csv ! -name prices_air.csv -delete
}
case $task in
  reproduce) for n in 920000 930000 940000 950000; do CX_H8_TRACE=1 run dev PL1 "$n";done;;
  lead) run TL1 TL1 920000;run solo solo 0;for n in 320000 330000;do run pl2 PL2 "$n";done;;
  short) for n in 820000 830000 840000 850000; do CX_H8_TRACE=1 run dev PL1 "$n";done;;
  lob) for n in 920000 930000 940000 950000;do CX_ARM=1.0 CX_H8_TRACE=1 run power PL1 "$n";done;;
  old*) for ((i=0;i<5;i++));do CX_H8_TRACE=1 CX_LIVE=1 run open PL2 "$((520000+50000*${task#old}+i*10000))";done;;
  fit*) for ((i=0;i<4;i++));do n=$((2100000+10000*(4*${task#fit}+i)));CX_H8_TRACE=1 run train PL1 "$n";CX_H8_TRACE=1 CX_LIVE=1 run training PL2 "$((n+300000))";done;;
  live*) for ((i=0;i<4;i++));do CX_H8_TRACE=1 CX_LIVE=1 run open PL2 "$((1400000+40000*${task#live}+i*10000))";done;;
  pl*) for ((i=0;i<4;i++));do CX_H8_TRACE=1 run pl PL1 "$((1100000+40000*${task#pl}+i*10000))";done;;
  cal) CX_CALIBRATION=1 run cal PL1 1790000;;
  tl) run TL1 TL1 1700000;run T2 T2 1700000;run solo solo 0;;
  tl2) run TL2S TL2S 1700000;;
esac
