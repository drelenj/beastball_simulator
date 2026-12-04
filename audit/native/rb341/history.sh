#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
book=${1:?workbook path required}
gates=audit/native/rb341/gates
mkdir -p "$gates"
replay() {
    for mode in "$@"; do
        test -s "$gates/$mode.json" && continue
        python3.13 -m audit.native.rb333.gates "$book" "$gates/$mode.json" --modes "$mode" || return
    done
}
replay compatibility R1 &
first=$!
(
replay core PLANNED
if ! test -s "$gates/RB332.json"; then
python3.13 - "$book" "$gates/RB332.json" <<'PY'
import json
import sys
from pathlib import Path

from audit.native.blitz1.gatecheck import KEYS, fixture
from audit.native.rb333.match import run

row = run('RB332', 1, Path(sys.argv[1]))
expected = fixture('audit/native/rb339/evidence/RB332-1.json.gz')
actual = {key: row[key] for key in KEYS}
assert all(value == expected[key] for key, value in actual.items()), actual
Path(sys.argv[2]).write_text(json.dumps(actual, indent=2)+'\n')
PY
fi
) &
second=$!
status=0
wait "$first" || status=1
wait "$second" || status=1
exit "$status"
