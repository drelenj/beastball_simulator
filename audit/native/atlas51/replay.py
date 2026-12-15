"""Recover omitted state coordinates, keyed by the original soak's event and hash evidence."""

from bisect import bisect_right
import gzip
import json
from pathlib import Path
import subprocess
import sys

from audit.native.soak import run

ROOT = Path(__file__).parent
SOURCE = "ed82c53da07741eef97d700c13c1220345a10ad3"
GAMES = "audit/native/soak/results/FINAL3_K10_RH-49062315384/games"


def manifest():
    paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", SOURCE, GAMES], text=True)
    rows = []
    for name in paths.splitlines():
        if name.endswith(".json.gz"):
            g = json.loads(gzip.decompress(subprocess.check_output(["git", "show", SOURCE + ":" + name])))
            assert g["status"] == "final"
            rows.append(
                {
                    k: g[k]
                    for k in (
                        "game_id",
                        "seed",
                        "teams",
                        "score",
                        "trace_hash",
                        "state_hash",
                        "config_digest",
                    )
                }
            )
    assert len(rows) == 210
    (ROOT / "source.json").write_text(json.dumps(rows, indent=1) + "\n")


def replay(game):
    cfg, teams = run.match_inputs("FINAL4_K10", tuple(game["teams"]))
    d = run.Build(game["seed"], cfg, teams).create(record=False)
    d.enable_stats()
    s, engine = d.port.m.s, d.port.m.e
    emit = engine.emit
    positions = []

    def watch(event, rule, **data):
        if event in ("control", "restart_awarded", "release", "handoff_complete"):
            team = data.get("team") if event == "restart_awarded" else s.owner
            if team in ("A", "B"):
                kind = data["kind"] if event == "restart_awarded" else "live"
                x, y = data["spot"] if event == "restart_awarded" else (s.ball.x, s.ball.y)
                positions.append(
                    [
                        s.now,
                        team,
                        kind,
                        round(abs(s.ends[team] - x), 3),
                        round(abs(y - 50), 3),
                        s.tackle_count,
                        s.possession_ms,
                        s.score[team],
                    ]
                )
        return emit(event, rule, **data)

    engine.emit = watch
    d.play(None)
    r = d.result()
    assert r["status"] == "final"
    for k in ("score", "trace_hash", "state_hash", "config_digest"):
        assert r[k] == game[k], (k, r[k], game[k])
    box = r["box_score"]
    pp = box["possessions"]
    starts = [p["start_ms"] for p in pp]
    rows = []
    seen = set()
    for t, team, kind, x, y, count, clock, score in positions:
        j = bisect_right(starts, t) - 1
        if j < 0 or pp[j]["team"] != team or (j, t, kind) in seen:
            continue
        seen.add((j, t, kind))
        scored = sum(v for ts, a, v, _ in box["scores"] if a == team and starts[j] < ts <= t)
        rows.append([j, t, kind, x, y, count, clock, pp[j]["points"] - scored])
    return rows


if __name__ == "__main__":
    if len(sys.argv) == 1:
        manifest()
    else:
        lane, total = map(int, sys.argv[1:])
        for g in json.loads((ROOT / "source.json").read_text())[lane::total]:
            data = replay(g)
            print(g["game_id"], len(data), flush=True)
            Path("states", g["game_id"] + ".gz").write_bytes(
                gzip.compress(json.dumps(data).encode(), mtime=0)
            )
