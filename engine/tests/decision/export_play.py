"""Write a D10 clip in audit/replay/export_replay.py format with pose and facing.
Usage: export_play.py BIN EXPANDED_ROOT OUT
"""

import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from layers import rows
from flight_review import decisions, intent


def encode(folder, seed, points):
    trace = []
    names = {}

    def read(ext):
        with (folder / f"{seed}.{ext}").open() as f:
            yield from csv.DictReader(f)

    events_by_player = decisions(read("log"))
    for row in read("csv"):
        t = int(row["ms"])
        if not trace or t != trace[-1]["t_ms"]:
            trace.append(
                dict(
                    t_ms=t,
                    period=1,
                    g_ms=600000 - t,
                    p_ms=30000 - t,
                    owner="A",
                    phase="live",
                    scoreA=0,
                    scoreB=0,
                    carrier=row["carrier"] or None,
                    arrows=[],
                    ball=[round(float(row["b" + k]), 4) for k in "xyz"],
                    players={},
                )
            )
        pid = row["id"]
        names[pid] = pid
        player = {
            k: round(float(row[k]), 4)
            for k in ("x", "y", "z", "vx", "vy", "height", "mass")
        }
        state = next((k for k in ["prone", "diving", "falling"] if int(row[k])), None)
        pose = ["empty", "exposed", "tucked", "braced", "loaded", "extended"][
            int(row["pose"])
        ]
        detail = intent(row)
        queue = events_by_player[pid]
        detail["decisions"] = []
        while queue and queue[0]["ms"] <= t:
            detail["decisions"].append(queue.pop(0))
        # A tick reports the choice made from its start snapshot.
        for pick in detail["decisions"]:
            if pick["ms"] == t and pick["action"] is not None:
                for k in ("action", "plan", "follow_up", "suspended"):
                    detail[k] = pick[k]
        player.update(
            gaze=float(row["gaze"]),
            top=float(row["top"]),
            intent=detail,
            team=row["team"],
            role=row["role"],
            facing=round(float(row["heading"]), 6),
            carrier=pid == row["carrier"],
            frozen=bool(int(row["frozen"])),
            fatigue=0,
            pose=state or ("airborne" if int(row["jump"]) == 2 else pose),
            carry_pose=pose,
        )
        trace[-1]["players"][pid] = player
    assert not any(events_by_player.values()), "decision after last frame"
    events = [
        dict(
            t_ms=int(r["ms"]),
            event=r["event"],
            data=dict(player=r["player"], target=r["target"], team=r["player"][:1]),
        )
        for r in read("events")
    ]
    events.sort(key=lambda e: e["t_ms"])
    assert all(len(r["players"]) == 26 for r in trace)
    assert all(0 < b["t_ms"] - a["t_ms"] <= 33 for a, b in zip(trace, trace[1:]))
    trace[-1]["scoreA"] = points
    return dict(
        teams=dict(A="D10 attack", B="D10 defence"),
        trace=trace,
        events=events,
        names=names,
        source=dict(
            seed=seed,
            config="CX-6K D10",
            every_ms=33,
            periods=[1],
            score=dict(A=points, B=0),
        ),
    )


def export(exe, root, out):
    out.mkdir(exist_ok=True, parents=True)
    records = [r for i in range(10) for r in rows(root / f"r{i}", "plays")]
    incidents = {
        x["seed"] for i in range(10) for x in rows(root / f"r{i}", "strike_context")
    }
    chosen = {}
    for label in ("contacts", "passes", "shots", "ms"):
        # Retain the lead's snapper collision case for paired inspection.
        for x in sorted(records, key=lambda r: (r["seed"] != "365", int(r["ms"]))):
            if label == "contacts" and x["seed"] not in incidents:
                continue
            if int(x[label]) and x["seed"] not in chosen:
                chosen[x["seed"]] = label
                if list(chosen.values()).count(label) == 3:
                    break
    assert len(chosen) == 12
    for seed, label in chosen.items():
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            subprocess.run(
                [
                    exe,
                    "engine/rules/section13.txt",
                    "engine/rules/epv-v1.txt",
                    temp,
                    "plays",
                    seed,
                ],
                check=True,
                env=dict(
                    os.environ,
                    CX_FAST_ONLY="1",
                    CX_REPLAY=temp,
                    CX_BATCH=str((int(seed) - 1) // 42),
                ),
            )
            assert rows(folder, "plays")[0] == next(
                r for r in records if r["seed"] == seed
            )
            data = encode(
                folder,
                seed,
                sum(
                    int(r["points"])
                    for r in rows(folder, "shots")
                    if r["outcome"] == "goal"
                ),
            )
            (out / f"{label}-{seed}.json").write_text(
                json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
            )


if __name__ == "__main__":
    export(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
