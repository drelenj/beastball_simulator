"""RB-3.53 read-only observers. Decisions and motor observations enter separate streams."""

from collections import Counter, defaultdict
from math import hypot, cos, sin
import sys, time
from audit.native.soak import run
from audit.native.atlas52.observe import save, load, bm
from audit.native.atlas51.sample import EVENTS, KEYS
from native import individuation as ind, prism_registry as prism
from .lab import ROOT

ARMS = ("PC7R", "GZ", "GZP")
BASE = "FINAL5_K10_PC7R"


def name(arm):
    return BASE if arm == "PC7R" else BASE + "_" + arm


def sample(arm, seed, limit=None):
    config, teams = run.match_inputs(name(arm))
    d = run.Build(seed, config, teams).create(record=False)
    d.enable_stats()
    p = d.port
    m = p.m
    s = m.s
    record = {}
    live = defaultdict(Counter)
    roles = {}
    flights = []
    current = None
    ground = []
    advance, restore = m.advance_ball, m.c3_restore
    step, capture, view, release = p.step, p.capture, p.view, m.e.release
    material = bm.params(config)
    previous = 0

    def move(ms, old_positions=None):
        nonlocal previous
        previous = len(ground)
        b = s.ball
        if b.carrier is None and b.z > b.radius and b.vz < 0:
            st = (b.x, b.y, b.z, b.vx, b.vy, b.vz)
            if bm.fly(st, ms / 1000, material, b.radius, True)[2]:
                lo, hi = 0.0, ms / 1000
                for _ in range(12):
                    mid = (lo + hi) / 2
                    if bm.fly(st, mid, material, b.radius, True)[2]:
                        hi = mid
                    else:
                        lo = mid
                ground.append(s.now + 1000 * hi)
        return advance(ms, old_positions)

    def rewind(*args, **kwargs):
        del ground[previous:]
        return restore(*args, **kwargs)

    def choose(pid, now, *args, **kw):
        v, b = view(pid, now, *args, **kw)
        if v:
            job = getattr(v, "play_directive", None)
            roles[pid] = (job[0] if job else "", getattr(p, "active_play", None))
        return v, b

    def observe_step():
        pre = s.live_ms
        readings = []
        for a in s.players.values():
            if not a.active or a.role == "archer":
                continue
            intent = getattr(a, "native_intent", None)
            kind = intent.kind if intent else None
            job, play = roles.get(a.id, ("", None))
            if play is not getattr(p, "active_play", None):
                job = ""
            states = ["ground"]
            if a.id == s.ball.carrier:
                states.append("carrier")
            if a.role == "keeper":
                states.append("keeper")
            if s.ball.mode.value in ("loose", "contested") and kind in (
                "pursue",
                "receive",
                "search",
            ):
                states.append("chase")
            if a.id != s.ball.carrier and job in (
                "VERT",
                "QUICK_ROUTE",
                "JET_CROSS",
                "JET_RECEIVE",
            ):
                states.append("route")
            if job in ("MAN", "LOCK", "LEVERAGE"):
                states.append("man")
            if job in ("ZONE", "COVER", "CAP"):
                states.append("zone")
            dx, dy = s.ball.x - a.x, s.ball.y - a.y
            distance = hypot(dx, dy)
            eye = p.gaze.get(a.id)
            x, y = (cos(eye.angle), sin(eye.angle)) if eye else a.facing
            outside = dx * x + dy * y < distance * cos(
                ind.visual_half_angle(a.native_individual["vision"])
            )
            beyond = distance > prism.radar_radius(a.native_registry["awareness"])
            readings.append((a.id, states, outside, beyond))
        step()
        dt = s.live_ms - pre
        if dt > 0:
            for pid, states, outside, beyond in readings:
                for state in states:
                    c = live[pid, state]
                    c["ms"] += dt
                    c["outside"] += dt * outside
                    c["beyond"] += dt * beyond
                    c["both"] += dt * (outside and beyond)

    def launch(pid, v, kind="pass", *args, **kwargs):
        nonlocal current
        target = args[0] if args else kwargs.get("target")
        q = s.players.get(target)
        distance = hypot(q.x - s.ball.x, q.y - s.ball.y) if q else None
        start = len(m.e.log)
        ok = release(pid, v, kind, *args, **kwargs)
        if ok:
            current = None
            if kind in ("pass", "shot"):
                e = next(e for e in m.e.log[start:] if e["event"] == "release")
                dst = s.attack_goal(s.players[pid].team)
                current = dict(
                    id=e["id"],
                    t=e["t_ms"],
                    kind=kind,
                    actor=pid,
                    target=target,
                    length=distance
                    if kind == "pass"
                    else hypot(s.ball.x - dst, s.ball.y - 50),
                    sightings={},
                    defenders=[
                        a.id
                        for a in s.players.values()
                        if a.active
                        and a.team != s.players[pid].team
                        and a.role != "archer"
                    ],
                    keeper=next(
                        a.id
                        for a in s.players.values()
                        if a.active
                        and a.team != s.players[pid].team
                        and a.role == "keeper"
                    ),
                )
                flights.append(current)
        return ok

    def sense(now, observers=None):
        nonlocal current
        capture(now, observers)
        if current and (s.ball.carrier or s.restart):
            current = None
        if current and now > current["t"]:
            for pid, frames in p.frames.items():
                f = frames[-1]
                if (
                    f.captured_ms == now
                    and f.ball_course
                    and pid not in current["sightings"]
                ):
                    current["sightings"][pid] = now - current["t"]

    p.step, p.view, p.capture = observe_step, choose, sense
    m.e.release = launch
    m.advance_ball, m.c3_restore = move, rewind
    wall = time.monotonic()
    d.play(limit)
    wall = time.monotonic() - wall
    result = d.result()
    record.update({k: result[k] for k in KEYS})
    record.update(
        wall=wall,
        seed=seed,
        config=name(arm),
        ground=ground,
        flights=flights,
        live=[[pid, state, v] for (pid, state), v in sorted(live.items())],
        official=[e for e in m.e.log if e["event"] in EVENTS],
    )
    ids = [
        e["id"]
        for e in record["official"]
        if e["event"] == "release" and e["data"]["kind"] in ("pass", "shot")
    ]
    assert ids == [f["id"] for f in flights]
    print(arm, seed, len(ids), len(live), record["score"], wall, flush=True)
    if limit:
        return record
    assert result["status"] == "final" and result["invariants"] == "passed"
    if arm == "PC7R":
        ref = load(ROOT.parent / "atlas51/PC7R" / f"{seed}.json.gz")
        for k in (
            "status",
            "invariants",
            "score",
            "trace_hash",
            "state_hash",
            "steps",
            "config_digest",
        ):
            assert record[k] == ref[k], k
    save(ROOT / "games" / f"{arm}-{seed}.gz", record)


if __name__ == "__main__":
    k = int(sys.argv[1])
    sample(ARMS[k // 4], k % 4 + 1)
