"""Viewer clips for imposed intentions. No decision score is inferred."""

import csv
import json
from collections import defaultdict
from pathlib import Path

DATA = Path("audit/native/cx/decisions/cx6j/grid.csv")


def render(root):
    with DATA.open() as f:
        bodies = list(csv.DictReader(f))[::4]
    with (root / "frames.csv").open() as f:
        by = defaultdict(lambda: defaultdict(dict))
        for row in csv.DictReader(f):
            key = row["group"], row["action"], int(row["body"]), float(row["rating"])
            by[key][int(row["ms"])][row["id"]] = row
    selection = defaultdict(list)
    # First include every action. Add different body/rating cells, in a
    # fixed order, until there are at least 12 clips in that group.
    for key in sorted(by, key=lambda k: (k[3] != 0.7, k[2] != 1, k)):
        g, label, size, rating = key
        group = selection[g]
        if len(group) < 12 or label not in [k[1] for k in group]:
            group.append(key)
    for g, items in selection.items():
        assert len(items) >= 12, g
        for key in items:
            _, label, size, rating = key
            body = bodies[size]
            trace = []
            seq = by[key]
            who = list(seq[0])
            # Retain the last observed sample for each tick. No interpolation.
            for t, players in sorted(seq.items()):
                assert list(players) == who, (key, t)
                actors = {}
                for pid, row in players.items():

                    def vec(prefix):
                        return [round(float(row[prefix + c]), 5) for c in "xyz"]

                    pose = [
                        "empty",
                        "exposed",
                        "tucked",
                        "braced",
                        "loaded",
                        "extended",
                    ][int(row["pose"])]
                    carrier = row["holder"] or None
                    role = "field"
                    if pid[0] == "A" and g in ("keeper", "archer"):
                        role = g.title()
                    actors[pid] = dict(
                        x=float(row["x"]),
                        y=float(row["y"]),
                        z=float(row["z"]),
                        vx=float(row["vx"]),
                        vy=float(row["vy"]),
                        team=pid[0],
                        height=float(body["height"]),
                        mass=float(body["mass"]),
                        facing=float(row["torso"]),
                        gaze=float(row["gaze"]),
                        role=role,
                        frozen=False,
                        fatigue=0,
                        carrier=pid == carrier,
                        top=22.352 * 0.7,
                        pose=(
                            "prone"
                            if int(row["prone"])
                            else (
                                "diving"
                                if int(row["dive"])
                                else "airborne" if int(row["jump"]) == 2 else pose
                            )
                        ),
                        carry_pose=pose,
                        hands=[vec("l"), vec("r")],
                        intent=dict(
                            action=dict(
                                family=label if pid == who[0] else "fixture",
                                target=None,
                                point=[float(row["x"]), float(row["y"])],
                            ),
                            plan=1,
                            follow_up=None,
                            suspended=None,
                            movement="script",
                            decisions=[],
                        ),
                    )
                pos = vec("b")
                if carrier in actors:
                    p = actors[carrier]
                    if g in ("tackling", "evasion") and label in (
                        "escape",
                        "retention",
                    ):
                        pos = [p["x"], p["y"], p["height"] / 2]
                trace.append(
                    dict(
                        t_ms=t,
                        period=1,
                        g_ms=600000 - t,
                        p_ms=30000 - t,
                        owner=carrier[:1] if carrier else "A",
                        phase="live",
                        scoreA=0,
                        scoreB=0,
                        carrier=carrier,
                        arrows=[],
                        ball=pos,
                        players=actors,
                    )
                )
            assert len(trace) > 1 and all(
                0 < b["t_ms"] - a["t_ms"] <= 33 for a, b in zip(trace, trace[1:])
            ), key
            events = [
                dict(t_ms=0, event="script", data=dict(action=label, player=who[0]))
            ]
            if g == "archer" and label == "release":
                for frame in trace:
                    if frame["ball"][0] != trace[0]["ball"][0]:
                        frame["arrows"] = [dict(zip("xyz", frame["ball"]), team="A")]
                        frame["ball"] = trace[0]["ball"]
            data = dict(
                teams=dict(A="Script A", B="Script B"),
                source=dict(
                    config="CX-6N " + g,
                    seed=label.removeprefix("launch_") if g == "bank" else "script",
                    periods=[1],
                    score=dict(A=0, B=0),
                    every_ms=32,
                    script=label,
                    body=[5, 50, 95][size],
                    rating=rating,
                ),
                trace=trace,
                events=events,
                names={p: p for p in who},
            )
            name = f"{g}/{label}-{size}-{int(10*rating)}.json"
            yield name, json.dumps(data, separators=(",", ":"), allow_nan=False)
