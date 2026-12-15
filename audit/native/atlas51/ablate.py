"""Run the unmodified 50d observer on switch subsets."""

from pathlib import Path
import gzip
import json
import sys
import time
from audit.native.atlas50d import observe
from audit.native.soak import run

ROOT = Path(__file__).parent
flags = run.CONFIGS["FINAL4_K10_PC8"]
drop = flags[-5:]


def main(lane, n):
    schedule = [("PC7R", i) for i in range(1, 5)] + [("minus_" + f, i) for f in drop for i in (1, 2)]
    for arm, seed in schedule[lane::n]:
        file = ROOT / arm / f"{seed}.json.gz"
        if file.exists():
            continue
        name = "FINAL4_K10_" + arm
        switches = (
            (*run.CONFIGS["FINAL4_K10_PC7"], "read_staging_stride")
            if arm == "PC7R"
            else tuple(f for f in flags if f != arm[6:])
        )
        run.CONFIGS[name] = switches
        t = time.monotonic()
        start = time.process_time()
        r = observe.play(name, run.DEFAULT_TEAMS, seed)
        r.update(
            wall=time.monotonic() - t,
            cpu=time.process_time() - start,
            seed=seed,
            config=name,
            switches=switches,
        )
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(gzip.compress(json.dumps(r).encode(), mtime=0))
        print(name, seed, r["score"], r["status"], r["invariants"], flush=True)


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
