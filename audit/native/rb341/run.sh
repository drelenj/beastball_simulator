#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
book=${1:?workbook path required}
lanes=${2:-$(python3.13 -c 'from audit.native.blitz1.lane import default_lanes; print(default_lanes())')}
step=${3:-01}
here=audit/native/rb341
mkdir -p "$here/logs"
for manifest in "$here"/0*.json; do
    stem=${manifest##*/}
    [[ "${stem:0:2}" < "$step" ]] && continue
    pids=()
    for ((lane=0;lane<lanes;lane++)); do
        python3.13 -m audit.native.blitz1.lane "$manifest" "$lane" "$book" --lanes "$lanes" >>"$here/logs/${stem%.json}-lane$lane.txt" 2>&1 &
        pids+=("$!")
    done
    failed=0
    for pid in "${pids[@]}"; do
        wait "$pid" || failed=1
    done
    (( failed == 0 )) || exit 1
done
