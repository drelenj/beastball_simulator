"""Replay all distinct K10 configurations on the frozen registry."""

import json
import sys
from pathlib import Path
from audit.native.soak.run import K10_IDENTITIES, CONFIGS, play


def main(i, n):
    old = json.loads(K10_IDENTITIES.read_text())
    tested = set()
    for name, row in old.items():
        if name not in CONFIGS or name in (
            "FINAL2_K10_CL",
            "FINAL3_K10_RH",
            "FINAL4_K10_PC7R",
            "FINAL4_K10_PC9",
            "FINAL4_K10_ATLAS_EB8",
        ):
            continue
        switches = tuple(CONFIGS[name])
        if switches in tested:
            continue
        tested.add(switches)
        if (len(tested) - 1) % n != i:
            continue
        game = play(name)
        assert game["status"] == "final" and game["invariants"] == "passed"
        for k in ("score", "state_hash", "config_digest", "trace_hash"):
            assert game[k] == row[k], (name, k, row[k], game[k])
        print(name, "PASS", flush=True)
        Path("history", name + ".json").write_text(json.dumps(row, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
