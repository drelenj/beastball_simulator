"""Fill the RB-3.50d game-table observer fields and require the original ablation identity."""

import gzip
import json
import sys

from audit.native.soak import run
from . import sample


def replay(arm, seed):
    dest = sample.ROOT / arm / f"{seed}.json.gz"
    before = json.load(gzip.open(dest))
    if arm.startswith("minus_"):
        flag = arm.removeprefix("minus_")
        run.CONFIGS[before["config"]] = tuple(s for s in run.CONFIGS["FINAL4_K10_PC8"] if s != flag)
    assert run.CONFIGS[before["config"]] == tuple(before["switches"])
    sample.play(arm, seed)
    current = json.load(gzip.open(dest))
    for key in (*sample.KEYS, "observations", "read_handoff"):
        assert current[key] == before[key], (arm, seed, key)
    current["switches"] = before["switches"]
    sample.save(dest, current)


if __name__ == "__main__":
    replay(sys.argv[1], int(sys.argv[2]))
