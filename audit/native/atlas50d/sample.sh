#!/bin/bash
# Run from the repository root with Python 3.13.
set -eu
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
dir=audit/native/atlas50d
sample() {
  local cfg=$1 name=$2 lanes=$3 i
  shift 3
  local pids=()
  for ((i=0;i<lanes;i++)); do
    $runner play "$cfg" "$dir/$name" "$i" "$lanes" "$@" &
    pids+=($!)
  done
  for pid in "${pids[@]}"; do wait "$pid"; done
}
two=(--game ga-s01 --game ga-s02)
four=("${two[@]}" --game ga-s03 --game ga-s04)
runner='python3.13 -m audit.native.atlas50d.observe'
if [[ ${1:-} != replay ]]; then
  sample FINAL4_K10_PC8 one 1 "${four[@]}"
  runner='python3.13 -m audit.native.soak.run'
  sample FINAL4_K10_ATLAS_EB7 eb 1 "${two[@]}"
fi
runner='python3.13 -m audit.native.soak.run'
sample FINAL4_K10_PC8 four 4 "${four[@]}"
sample FINAL4_K10_ATLAS_EB7 eb4 4 "${two[@]}"
