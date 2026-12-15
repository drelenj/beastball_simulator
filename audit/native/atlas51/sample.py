"""Keep released, interrupted and rejected motor outcomes separate from beliefs."""

import gzip
import json
from pathlib import Path
import sys
from time import monotonic, process_time
from unittest.mock import patch
from native import cognition as C
from audit.native.soak import run
from audit.native.atlas50d.observe import install
from audit.native.rh48 import evidence

ROOT = Path(__file__).parent
KEYS = (
    "score",
    "state_hash",
    "trace_hash",
    "config_digest",
    "invariants",
    "status",
    "box_score",
    "play_calls",
    "steps",
)
EVENTS = (
    "release",
    "restart_release",
    "handoff_complete",
    "handoff_start",
    "handoff_fumble",
    "goal",
    "control",
    "touch",
    "boundary",
    "tackle_count",
    "c3_hold_start",
    "c3_hold_end",
    "strip",
    "restart_awarded",
    "foul",
    "foul_award",
    "snap_violation",
    "period_end",
    "keeper_contact",
)


def save(path, data):
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))


def play(name, seed):
    cfg = "FINAL4_K10_" + ("ATLAS_" if name.startswith("EB") else "") + name
    config, teams = run.match_inputs(cfg)
    d = run.Build(seed, config, teams).create(record=False)
    d.enable_stats()
    p = d.port
    stack, finish = install(d, teams)
    decide = C.decide
    count = 0
    choices = []
    actors = set()

    def observe(v, b, **kw):
        nonlocal count
        i, r = decide(v, b, **kw)
        count += 1
        actors.add(v.athlete)
        if "ep_selected" in r:
            label, value, branches = r.get("ep_technique", r["ep_selected"])
            choices.append(
                dict(
                    t=v.delivered_ms,
                    actor=v.athlete,
                    sign=v.attack_sign,
                    xy=(v.x, v.y),
                    action=i.kind,
                    target=i.target,
                    command=i.intent_id + "/command",
                    label=label,
                    value=value,
                    branches=branches,
                    recovery=r["ep_recovery"][label],
                    menu=r["ep_options"],
                    horizon_ms=p.decision_interval_ms(v.athlete),
                    held=bool(v.own_held),
                )
            )
        return i, r

    start, cpu = monotonic(), process_time()
    with stack, patch.object(C, "decide", observe):
        d.play(None)
    wall, seconds = monotonic() - start, process_time() - cpu
    result = d.result()
    row = {k: result[k] for k in KEYS}
    assert row["status"] == "final" and row["invariants"] == "passed"
    row.update(
        seed=seed,
        config=cfg,
        wall=wall,
        cpu=seconds,
        decisions=count,
        players=len(actors),
        observations=finish(),
        choices=choices,
        read_handoff=evidence.collect(p.m.e.log),
        outcomes=[(x.command_id, x.status, x.resolved_ms) for x in p.outcomes],
        official=[e for e in p.m.e.log if e["event"] in EVENTS],
    )
    save(ROOT / name / f"{seed}.json.gz", row)
    print(cfg, seed, row["score"], wall, len(choices), flush=True)


if __name__ == "__main__":
    play(sys.argv[1], int(sys.argv[2]))
