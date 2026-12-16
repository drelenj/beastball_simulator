"""Fixed r000 and r001, seeds 1..4. No refitting or selection by outcome."""

import sys
from unittest.mock import patch
from .observe import ROOT, save, bm
from audit.native.atlas51 import sample
from audit.native.soak import run


def run_one(pair, seed):
    teams = run.schedule()[2 * pair]["teams"]
    inputs = run.match_inputs
    setup = sample.install
    ground = []

    def install(d, teams):
        m = d.port.m
        bstep, restore = m.advance_ball, m.c3_restore
        n = 0

        def step(ms, old_positions=None):
            nonlocal n
            n = len(ground)
            b = m.s.ball
            if not b.carrier and b.z > b.radius and b.vz < 0:
                incoming = (b.x, b.y, b.z, b.vx, b.vy, b.vz)
                P = bm.params(d.port.config)
                if bm.fly(incoming, ms / 1000, P, b.radius, True)[2]:
                    lo, hi = 0.0, ms / 1000
                    for _ in range(12):
                        mid = (lo + hi) / 2
                        if bm.fly(incoming, mid, P, b.radius, True)[2]:
                            hi = mid
                        else:
                            lo = mid
                    ground.append(m.s.now + 1000 * hi)
            return bstep(ms, old_positions)

        def rewind(*a, **k):
            del ground[n:]
            return restore(*a, **k)

        m.advance_ball, m.c3_restore = step, rewind
        return setup(d, teams)

    def write(path, row):
        for key in ("observations", "read_handoff", "play_calls"):
            row.pop(key)
        for c in row["choices"]:
            c.pop("menu")
        save(
            ROOT / "heldout" / f"{pair}-{seed}.gz",
            dict(row, teams=teams, ground=ground),
        )

    with (
        patch.object(run, "match_inputs", lambda cfg: inputs(cfg, teams)),
        patch.object(sample, "install", install),
        patch.object(sample, "save", write),
    ):
        sample.play("PC9", seed)


if __name__ == "__main__":
    run_one(*map(int, sys.argv[1:]))
