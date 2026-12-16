"""Read-only RB-3.51 replay. The observer never writes to a belief or consumes RNG."""

from pathlib import Path
import gzip, json, math, sys
from unittest.mock import patch
from native import cognition, port
from native.rulebook import ball_material as bm
from audit.native.soak import run

ROOT = Path(__file__).parent


def load(path):
    return json.load(gzip.open(path))


def save(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(
        gzip.compress(
            json.dumps(rows, allow_nan=False, separators=(",", ":")).encode(), mtime=0
        )
    )


def pose(k, m):
    off = getattr(k, "c4c_launch", None)
    return dict(
        x=k.x,
        y=k.y,
        z=k.z,
        vx=k.vx,
        vy=k.vy,
        h=k.a.height,
        reach=m.c4c_reach(k),
        accel=k.a.acceleration * (0.55 + 0.45 * k.fatigue),
        speed=k.a.maximum_speed * (0.7 + 0.3 * k.fatigue),
        hands=off["off"] if off else (0, 0, 0.62 * k.a.height),
        posture=k.posture,
    )


def play(arm, seed, limit=None):
    old = load(ROOT.parent / "atlas51" / arm / f"{seed}.json.gz")
    cfg, teams = run.match_inputs(old["config"])
    d = run.Build(seed, cfg, teams).create(record=False)
    d.enable_stats()
    p = d.port
    m = p.m
    s = m.s
    decisions = {}
    rows = []
    active = None
    decide = cognition.decide
    release = m.e.release
    advance = m.advance_ball
    motor = port.plan_keeper_motor
    ground = []

    def choose(v, b, **kw):
        i, r = decide(v, b, **kw)
        if v.role == "keeper":
            a = i.auxiliary if i.kind == "keeper_control" else None
            c = b.ball_course
            rec = dict(
                t=s.now,
                capture=c.captured_ms if c else None,
                course=[c.x, c.y, c.z, c.vx, c.vy, c.vz] if c else None,
                kind=a.kind if a else i.kind,
                reason=a.reason if a else None,
                target=a.target if a else None,
                xy=[v.x, v.y],
            )
            decisions[v.athlete] = rec
            if active and v.athlete == active["keeper"]:
                active["decisions"].append(rec)
        return i, r

    def launch(pid, velocity, kind="pass", *args, **kwargs):
        nonlocal active
        shooter = s.players[pid]
        ok = release(pid, velocity, kind, *args, **kwargs)
        if ok:
            active = None
            if kind == "shot" or (kind == "pass" and limit == -1 and s.now == 100926):
                k = next(
                    q
                    for q in s.players.values()
                    if (q.team != shooter.team) == (kind == "shot")
                    and q.active
                    and q.role == "keeper"
                )
                pending = p.pending.get(pid)
                intent = pending["cmd"].intent if pending else None
                active = dict(
                    t=s.now,
                    actor=pid,
                    origin=(s.ball.x, s.ball.y, s.ball.z),
                    v=velocity,
                    aim=(*intent.aim, intent.height) if intent else None,
                    requested=intent.speed if intent else None,
                    accuracy_sd=shooter.native_throw_error_base_deg,
                    capacity=shooter.native_max_throw_speed,
                    fatigue=shooter.fatigue,
                    keeper=k.id,
                    gx=s.ends[k.team],
                    release=pose(k, m),
                    initial=decisions.get(k.id),
                    decisions=[],
                    motors=[],
                    plane=None,
                    closest=None,
                    material=bm.params(cfg),
                    radius=s.ball.radius,
                )
                rows.append(active)
        return ok

    def plan(i, body, *args, **kwargs):
        result = motor(i, body, *args, **kwargs)
        if active and body.athlete == active["keeper"]:
            stream = active["motors"]
            if not stream or stream[-1][1] != result.kind:
                stream.append((s.now, result.kind))
        return result

    # C3 shortens trials to the earliest event. Undo observer changes on a retry.
    restore = m.c3_restore
    snapshot = None

    def rewind(*args, **kwargs):
        nonlocal active
        if snapshot:
            active, n, closest, cross = snapshot
            del ground[n:]
            if active:
                active["closest"], active["plane"] = closest, cross
        return restore(*args, **kwargs)

    m.c3_restore = rewind

    def step(ms, old_positions=None):
        nonlocal active, snapshot
        snapshot = (
            active,
            len(ground),
            active and active["closest"],
            active and active["plane"],
        )
        b = s.ball
        if b.carrier is not None or s.restart is not None:
            active = None
        pre = (b.x, b.y, b.z)
        incoming = (*pre, b.vx, b.vy, b.vz)
        when = s.now
        events = advance(ms, old_positions)
        if not b.carrier and incoming[5] < 0 and b.vz >= 0 and pre[2] > b.radius:
            lo, hi = 0.0, ms / 1000
            for _ in range(12):
                mid = (lo + hi) / 2
                if bm.fly(incoming, mid, bm.params(cfg), b.radius, True)[2]:
                    hi = mid
                else:
                    lo = mid
            ground.append(when + 1000 * hi)
        if active and ms:
            k = s.players[active["keeper"]]
            now = b.x, b.y, b.z
            off = getattr(k, "c4c_launch", None)
            ox, oy, oz = off["off"] if off else (0.0, 0.0, 0.62 * k.a.height)
            start = (old_positions or {}).get(k.id, (k.x, k.y, k.z))
            delta = (
                pre[0] - start[0] - ox,
                pre[1] - start[1] - oy,
                pre[2] - start[2] - oz,
            )
            end = (b.x - k.x - ox, b.y - k.y - oy, b.z - k.z - oz)
            dv = [y - x for x, y in zip(delta, end)]
            frac = min(
                1.0,
                max(
                    0.0,
                    -sum(x * y for x, y in zip(delta, dv))
                    / max(1e-15, sum(z * z for z in dv)),
                ),
            )
            gap = math.hypot(*(x + frac * y for x, y in zip(delta, dv)))

            def sample(f):
                return dict(
                    t=when + ms * f,
                    ball=[a + f * (b - a) for a, b in zip(pre, now)],
                    xyz=[a + f * (b - a) for a, b in zip(start, (k.x, k.y, k.z))],
                    hands=[ox, oy, oz],
                    eligible=k.eligible(when),
                    posture=k.posture,
                    ready=getattr(k, "native_keeper_flight", None),
                )

            if active["closest"] is None or active["closest"]["gap"] > gap:
                active["closest"] = dict(sample(frac), gap=gap)
            gx = active["gx"]
            if (
                not active["plane"]
                and (pre[0] - gx) * (now[0] - gx) <= 0
                and pre[0] != now[0]
            ):
                active["plane"] = sample((gx - pre[0]) / (now[0] - pre[0]))
        return events

    m.e.release = launch
    m.advance_ball = step
    with (
        patch.object(cognition, "decide", choose),
        patch.object(port, "plan_keeper_motor", plan),
    ):
        if limit == -1:
            assert (arm, seed) == ("EB8", 1)
            d.play(1400)
            row = next(r for r in rows if r["t"] == 100926)
            assert next(e for e in m.e.log if e["id"] == 1101) == next(
                e for e in old["official"] if e["id"] == 1101
            )
            save(ROOT / "own.gz", dict(row, id=1062))
            return
        d.play(limit)
    if limit:
        print(len(rows), str(rows[:1])[:2200])
        return
    result = d.result()
    for k in (
        "score",
        "state_hash",
        "trace_hash",
        "config_digest",
        "invariants",
        "status",
        "steps",
    ):
        assert result[k] == old[k], (arm, seed, k, result[k], old[k])
    shots = [
        e
        for e in old["official"]
        if e["event"] == "release" and e["data"]["kind"] == "shot"
    ]
    assert len(shots) == len(rows)
    for e, r in zip(shots, rows, strict=True):
        assert e["t_ms"] == r["t"] and e["data"]["player"] == r["actor"]
        r["id"] = e["id"]
    save(
        ROOT / "witness" / f"{arm}-{seed}.gz",
        dict(shots=rows, ground=ground, trace=result["trace_hash"]),
    )
    print(arm, seed, len(rows), result["trace_hash"])


if __name__ == "__main__":
    play(sys.argv[1], *map(int, sys.argv[2:]))
