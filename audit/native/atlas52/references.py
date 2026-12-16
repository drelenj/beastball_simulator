"""Replay each distinct K10 configuration once. Retain archived aliases verbatim."""

import json
from pathlib import Path
import sys
from audit.native.soak import run

ROOT = Path(__file__).parent
OLD = json.loads(run.K10_IDENTITIES.read_text())
GROUPS = {}
for name, flags in run.CONFIGS.items():
    # Keep RB-3.52 replay groups fixed when later diagnostics add aliases.
    if "gaze" in flags or "pitch_error" in flags:
        continue
    if (name in OLD and name != "FINAL2_K10_CL") or name.startswith("FINAL5"):
        GROUPS.setdefault(tuple(flags), []).append(name)


def replay(i, n):
    for names in list(GROUPS.values())[i::n]:
        g = run.play(names[0])
        assert g["status"] == "final" and g["invariants"] == "passed"
        row = {k: g[k] for k in ("score", "trace_hash", "state_hash", "config_digest")}
        row["workbook_sha256"] = run.K10_BOOK_SHA
        for name in names:
            if name in OLD:
                assert row == OLD[name], (name, row, OLD[name])
        print(names, row, flush=True)
        dest = ROOT / "pins"
        dest.mkdir(exist_ok=True)
        (dest / (names[0] + ".json")).write_text(json.dumps(row, sort_keys=True) + "\n")


def pin():
    out = OLD.copy()
    for names in GROUPS.values():
        row = json.loads((ROOT / "pins" / (names[0] + ".json")).read_text())
        for name in names:
            if name in OLD:
                assert row == OLD[name]
            out[name] = row
    run.K10_IDENTITIES.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    for n in out:
        if n.startswith("FINAL5"):
            assert run.preflight_reference(n, run.BOOK) == out[n]


if __name__ == "__main__":
    if sys.argv[1:]:
        replay(*map(int, sys.argv[1:]))
    else:
        pin()
