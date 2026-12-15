#!/bin/bash
# Run from repository root on CPython 3.13.
set -eu
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
D=audit/native/atlas50d/revision
function record_group {
  local arm=$1 count=$2 procs=() n
  for ((n=1;n<=count;n++)); do
    if [[ ! -s $D/$arm/$n.json.gz ]]; then
       python3.13 -m audit.native.atlas50d.revision.sample "$arm" "$n" >"$D/$arm-$n.log" 2>&1 &
       procs+=("$!")
    fi
  done
  for p in "${procs[@]}"; do wait "$p"; done
}
function replay_group {
  local cfg=$1 count=$2 name=$3 args=()
  for ((i=1;i<=count;i++)); do args+=(--game ga-s0$i); done
  python3.13 -m audit.native.soak.run play "FINAL4_K10_$cfg" "$D/$name" 0 1 "${args[@]}"
}
case "${1:-all}" in
baseline) record_group PC7 4;;
new) record_group PC8 4; record_group EB7 2;;
serial) replay_group PC8 4 serial; replay_group ATLAS_EB7 2 adaptive;;
all) bash "$0" baseline; bash "$0" new; bash "$0" serial;;
esac
