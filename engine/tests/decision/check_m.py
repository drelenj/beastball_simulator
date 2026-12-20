"""Reproducibility checks for CX-6M. Behavioural targets are in the checkpoint."""

from pathlib import Path
from collections import Counter
import json
import math
import sys

from ladder import records, summary
from layers import rows
from verify_clips import audit

evidence = Path("audit/native/cx/decisions/cx6m")


def verify(folder):
    assert (folder / "loose-v1.txt").read_bytes() == Path(
        "engine/rules/loose-v1.txt"
    ).read_bytes()
    assert len(rows(folder, "plays")) == 420
    assert len(rows(folder, "D3")) == 7
    assert len(rows(folder, "forearms")) == 108
    audit(folder, subset=True)
    verify_ladders(folder)


def verify_ladders(folder):
    for rung, n in (("PL1", 108), ("PL2", 216), ("TL1", 756), ("TL2", 84)):
        plays = rows(folder, rung + "_plays")
        assert len(plays) == n == len({r["seed"] for r in plays})
        expected = rows(folder, rung)[0]
        assert all(str(v) == expected[k] for k, v in summary(plays).items())
        clips = list((folder / rung / "replays").glob("*.json"))
        assert len(clips) == 12
        for path in clips:
            data = json.loads(path.read_text())
            case = plays[int(path.stem) - 1]
            assert case["seed"] == path.stem
            last = -1
            total = Counter()
            for frame in data["trace"]:
                assert 0 < frame["t_ms"] - last <= 33
                assert len(frame["players"]) == int(case["attack"]) + int(
                    case["defence"]
                )
                for who, player in frame["players"].items():
                    assert math.isfinite(player["gaze"])
                    plan = player["intent"]
                    assert {"action", "plan", "follow_up", "suspended"} <= plan.keys()
                    for event in plan["decisions"]:
                        assert last < event["ms"] <= frame["t_ms"]
                        total[who] += 1
                last = frame["t_ms"]
            assert last == int(case["ms"]) and total
        print(rung, n, "plays and 12 clips checked")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        verify(evidence)
    else:
        # Replay a seed in each rung in CI, comparing the full observed row.
        folder, rung = sys.argv[1:]
        expected = rows(evidence, rung + "_plays")[0]
        for k, v in records(Path(folder))[0].items():
            if v != expected[k]:
                assert float(v) == float(expected[k]), (rung, k, v, expected[k])
