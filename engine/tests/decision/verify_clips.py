"""Validate the exported CX-6K and CX-6L recordings and measure the first 600 ms."""

import csv
import gzip
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from flight_review import angle, decisions, rows, save


def audit(root, subset=False):
    clips = {
        int(json.loads(p.read_text())["source"]["seed"]): p
        for p in (root / "replays").glob("*.json")
    }
    assert len(clips) == 12
    timeline = defaultdict(list)
    counts = Counter()
    for p in sorted((root / "intent").glob("*.gz")):
        with gzip.open(p, "rt") as f:
            for x in csv.DictReader(f):
                k = int(x["seed"])
                counts[k] += 1
                if k in clips:
                    timeline[k].append(x)
    assert counts == {int(g["seed"]): int(g["decisions"]) for g in rows(root, "plays") if not subset or int(g["seed"]) in clips}
    print(sum(counts.values()), "logged decisions")
    report = []
    for seed, path in sorted(clips.items()):
        clip = json.loads(path.read_text())
        expected = decisions(timeline[seed])
        last = -1
        n = 0
        for frame in clip["trace"]:
            assert 0 < frame["t_ms"] - last <= 33
            assert len(frame["players"]) == 26
            for who, athlete in frame["players"].items():
                assert math.isfinite(athlete["gaze"])
                detail = athlete["intent"]
                for key in ("action", "plan", "follow_up", "suspended"):
                    assert key in detail
                for event in detail["decisions"]:
                    assert last < event["ms"] <= frame["t_ms"]
                    assert event == expected[who].pop(0)
                    n += 1
            last = frame["t_ms"]
        assert not any(expected.values())
        report.append(
            dict(
                clip=path.stem,
                frames=len(clip["trace"]),
                actors=len(clip["names"]),
                decisions=n,
                end_ms=last,
            )
        )
    save(root, "replay_check", report)
    print(sum(x["decisions"] for x in report), "decisions in clips")


def visibility(root, prefix=""):
    # D10 fields use the centre rating for all athletes, including Vision.
    p = {}
    for line in Path("engine/rules/physical-v1.txt").read_text().splitlines():
        if "=" in (data := line.partition("#")[0]):
            keys, values = data.split("=")
            p.update(zip(keys.split(), values.split()))
    half = math.radians(
        float(p["cone_base"]) + float(p["cone_vision"]) * float(p["centre"])
    )
    samples = defaultdict(Counter)
    with gzip.open(root / (prefix + "commands.csv.gz"), "rt") as f:
        for r in csv.DictReader(f):
            who = r["id"]
            if not who.startswith("B:") or int(who[2:]) >= 11 or int(r["ms"]) > 600:
                continue
            c = samples[int(r["seed"]), who]
            c["n"] += 1
            c["fresh_ball"] += int(r["ball_seen"])
            c["held"] += int(r["held"])
            c["fresh_carrier"] += int(r["held"]) * int(r["carrier_seen"])
            c["turn_ms"] = int(r["turn_ms"])
            c["cone"] += angle(float(r["gaze"]), float(r["ball_dir"])) <= half
            c["back_to_ball"] += (
                angle(float(r["torso"]), float(r["ball_dir"])) > math.pi / 2
            )
            c[r["mode"]] += 1
    out = []
    for row in rows(root, prefix + "opening" if prefix else "defenders"):
        if not row["id"].startswith("B:"):
            continue
        c = samples[int(row["seed"]), row["id"]]
        if not prefix:
            assert c["n"] == int(row["samples"])
        out.append(
            dict(
                seed=row["seed"],
                id=row["id"],
                turn_ms=c["turn_ms"],
                **{
                    k: c[k]
                    for k in (
                        "n",
                        "cone",
                        "back_to_ball",
                        "forward",
                        "back",
                        "open",
                        "shuffle",
                        "hold",
                    )
                },
                stayed_in_cone=int(c["cone"] == c["n"]),
                fresh_ball=c["fresh_ball"],
                held=c["held"],
                fresh_carrier=c["fresh_carrier"],
            )
        )
    assert len(samples) == len(out) == 420 * 11
    print(sum(samples.values(), Counter()), sum(x["stayed_in_cone"] for x in out))
    save(root, prefix + "orientation", out)


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    if (directory / "baseline_commands.csv.gz").exists():
        visibility(directory, "baseline_")
    visibility(directory)
    audit(directory)
