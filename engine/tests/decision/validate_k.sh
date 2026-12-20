#!/usr/bin/env bash
# One independent ten-seed D10 validation shard or a range. Run from root.
set -eu
export CX_FAST_ONLY=1
if [[ ${3:-0} == 0 && ${4:-9} == 9 ]]; then
  bash "$0" "$1" "$2" 0 4 &
  first=$!
  bash "$0" "$1" "$2" 5 9
  wait "$first"
  exit
fi
for i in $(seq "${3:-0}" "${4:-9}"); do
  dest=$2/r$i
  mkdir -p "$dest"
  CX_BATCH=$i CX_LOG="$dest" "$1" engine/rules/section13.txt engine/rules/epv-v1.txt "$dest" plays > "$dest/out" 2>&1
  for ext in log step bow; do
    case $ext in
      log) name=trace;;
      *) name=$ext;;
    esac
    cat "$dest"/*."$ext" | gzip -n > "$dest/$name.gz"
    rm "$dest"/*."$ext"
  done
  gzip -n "$dest"/*.csv
  echo "Finished batch $i"
done
