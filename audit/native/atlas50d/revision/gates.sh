#!/bin/bash
set -eu
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
root=audit/native/atlas50d/revision
for cfg in FINAL4_K10_PC7 FINAL4_K10_ATLAS_EB6 FINAL4_K10; do
  echo "$cfg"
  python3.13 -m audit.native.soak.run preflight "$cfg"
done >"$root/preflight.txt"
