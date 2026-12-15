#!/bin/bash
# Refresh every distinct active, pinned K10 seed-1 identity.
set -eu
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
D=audit/native/atlas50d/revision
mkdir -p "$D/history"
while read -r cfg; do
  i=$((${i:-0}+1))
  if (( (i-1)%2 != $1 )); then continue; fi
  path="$D/history/$cfg.txt"
  if ! grep -q '^PREFLIGHT PASS' "$path" 2>/dev/null; then
    python3.13 -m audit.native.soak.run preflight "$cfg" >"$path"
  fi
done < <(python3.13 - <<'PY'
import json
from audit.native.soak.run import CONFIGS,K10_IDENTITIES
used=set()
for cfg,row in json.loads(K10_IDENTITIES.read_text()).items():
    if cfg not in CONFIGS or cfg in ('FINAL4_K10_PC8','FINAL4_K10_ATLAS_EB7'): continue
    if cfg in ('FINAL4_K10_PC7','FINAL4_K10_ATLAS_EB6','FINAL4_K10'):continue
    key=tuple(CONFIGS[cfg])
    if key not in used and cfg not in ('FINAL2_K10_CL','FINAL3_K10_RH'):
        used.add(key)
        print(cfg)
PY
)
