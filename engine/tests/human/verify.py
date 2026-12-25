"""Verify the engineering contracts without converting sport misses into passes."""

import csv
import json
import sys
from pathlib import Path
from collections import Counter

build = Path(sys.argv[1])
base = Path("audit/native/cx/h2")


def read(file):
    with file.open() as rows:
        return list(csv.DictReader(rows))


def compare(f, key):
    source = base.with_name("h3") if f.name == "keeper.csv" else base
    if len(sys.argv) > 2 and f.name in {"keeper.csv", "air.csv"}:
        source = Path(sys.argv[2])
    if len(sys.argv) > 3 and f.name == "keeper.csv":
        source = Path(sys.argv[3])
    expected = read(source / f.name)
    current = read(f)
    assert len(expected) == len(current)
    for a, b in zip(expected, current, strict=True):
        for k in key:
            assert float(a[k]) == float(b[k]), (f, k, a, b)


compare(
    build / "radius/keeper.csv",
    "speed radius distance rating attempts saves hand_first body_first".split(),
)
compare(
    build / "nulla/air.csv",
    "distance attempts reachable window secure forearm hand body".split(),
)
compare(build / "nulla/blocks.csv", "body rating n held_past_2500".split())
for row in read(build / "anchors.csv"):
    verdict = float(row["low"]) <= float(row["result"]) <= float(row["high"])
    assert (row["status"] == "PASS") == verdict
labels = Counter()
for replay in (base / "replays").glob("*/*.json"):
    data = json.loads(replay.read_text())
    labels[replay.parent.name, data["source"]["script"]] += 1
    assert len(data["trace"]) >= 2 and data["events"]
    for frame in data["trace"]:
        assert len(frame["ball"]) == 3
        for row in frame["players"].values():
            assert "gaze" in row and "intent" in row and "facing" in row
for case in read(base / "certification.csv"):
    assert case["Action"].startswith("air ") or labels[case["Group"], case["Action"]]
print(sum(labels.values()), "replay files verified")

from zipfile import ZipFile
for rung in ["PL1","TL1"]:
    with ZipFile(base/rung/"replays.zip") as clips:
        assert len(clips.namelist()) >= 12
        for clip in clips.namelist():
            rows=json.loads(clips.read(clip))["trace"]
            assert any(a["intent"]["decisions"] for r in rows for a in r["players"].values())
            assert all("gaze" in a for r in rows for a in r["players"].values())
