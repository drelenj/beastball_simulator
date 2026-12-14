#!/bin/bash
# Run from the repository root with Python 3.13.
set -eu
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
dir=audit/native/atlas50b
sample() {
  local cfg=$1 name=$2 lanes=$3 i
  shift 3
  local pids=()
  for ((i=0;i<lanes;i++)); do
    python3.13 -m audit.native.soak.run play "$cfg" "$dir/$name" "$i" "$lanes" "$@" &
    pids+=($!)
  done
  for pid in "${pids[@]}"; do wait "$pid"; done
}
two=(--game ga-s01 --game ga-s02)
four=("${two[@]}" --game ga-s03 --game ga-s04)
if [[ ${1:-} != replay ]]; then
  sample FINAL4_K10_PC6 one 1 "${four[@]}"
  sample FINAL4_K10_ATLAS_EB5 eb 1 "${two[@]}"
fi
sample FINAL4_K10_PC6 four 4 "${four[@]}"
sample FINAL4_K10_ATLAS_EB5 eb4 4 "${two[@]}"
python3.13 -m audit.native.atlas50b.report
