#!/usr/bin/env bash
set -euo pipefail
root=$(git rev-parse --show-toplevel)
cd "$root"
export PYTHONPATH="$root${PYTHONPATH:+:$PYTHONPATH}"
book=${1:?Supply the original ratings 0.4 workbook}
dir=audit/native/blitz1
scratch=$(mktemp -d)
trap 'rm -r -- "$scratch"' EXIT
python3.13 -m audit.native.blitz1.schedule "$book" > "$scratch/schedule.json"
cmp "$dir/schedule.json" "$scratch/schedule.json"
python3.13 -m audit.native.blitz1.parity_check "$book" --check
python3.13 -m audit.native.blitz1.league "$book" --check
python3.13 -m audit.native.blitz1.labs > "$scratch/labs.json"
cmp "$dir/labs.json" "$scratch/labs.json"
python3.13 -m audit.native.blitz1.episodes --check
python3.13 -m audit.native.blitz1.reduce --check
python3.13 -m audit.native.blitz1.selection --check
python3.13 -m audit.native.blitz1.profiles "$book" --check
python3.13 -m audit.native.blitz1.gatecheck --check
python3.13 -m audit.native.blitz1.remaining --check
python3.13 -m audit.native.blitz1.checkpoint --check
echo "Offline reproduction passed"
