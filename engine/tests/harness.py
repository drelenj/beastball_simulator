"""PARITY consumes reference snapshots. SPEC consumes independent scenario records."""

from pathlib import Path
from math import sin, cos, sqrt
import hashlib, json, sys
from audit.native.cx.reference import driver, F, OUT
from engine.python.snapshot import decode, encode, harvest
from native.rulebook import ball_material
import _cx

ROOT = Path(__file__).resolve().parents[1]
RULES = str(ROOT / "rules/section13.txt")


def compare(test, inputs, expected, actual, tolerance=0.0):
    for field in sorted(set(expected) | set(actual)):
        if field in expected and field in actual:
            a, b = expected[field], actual[field]
            if a == b or (tolerance and abs(a - b) <= tolerance):
                continue
        raise AssertionError(
            json.dumps(
                dict(
                    test=test,
                    inputs=inputs,
                    field=field,
                    expected=expected.get(field),
                    actual=actual.get(field),
                )
            )
        )


def parity():
    cx = _cx.Match(RULES)
    from audit.native.soak.run import match_inputs
    from engine.python.roster import import_k10

    rows = import_k10(cx, match_inputs()[1])
    assert len(rows) == 44
    # K10 workbook authors all general ratings and three specialist columns.
    for code in _cx.Rating.__members__.values():
        if code in (
            _cx.Rating.Injury,
            _cx.Rating.Deceleration,
            _cx.Rating.Archery,
            _cx.Rating.Suppression,
        ):
            authored = 0
        elif code in (
            _cx.Rating.Goalkeeping,
            _cx.Rating.Disruption,
            _cx.Rating.BowAccuracy,
        ):
            authored = 4
        else:
            authored = 44
        assert sum(code in row for row in rows) == authored, code
    for i, row in enumerate(rows):
        assert cx.known_others(i) == 43
        for r in _cx.Rating.__members__.values():
            assert cx.rating(i, r) == row.get(r)
    geom = driver(F, 1).port.geom
    tags = set()
    checks = 0
    for job in range(4):
        for i in range(25):
            path = OUT / f"{job}-{i:02}.gz"
            meta, wire = harvest(path)
            tags.update(meta["tags"])
            snap = _cx.Snapshot.read(wire)
            ref, ext = decode(snap.write())
            assert wire == snap.write() == encode(ref, ext)
            assert (
                snap.state_hash() == meta["state_hash"]
                and snap.hash() == hashlib.sha256(wire).hexdigest()
            )
            b = ref["ball"]
            positions, ball, radius = snap.geometry()
            assert ball == [b[k] for k in "xyz"] and radius == b["radius"]
            p = [b["y"], b["z"], b["radius"]]
            compare(
                "goal",
                dict(meta, ball=b),
                dict(goal=geom.legal_goal(*p)),
                dict(goal=cx.goal(*ball[1:], radius)),
            )
            for name, a in ref["players"].items():
                assert positions[name] == [a[k] for k in "xyz"]
                z = geom.zone(a["x"], a["y"])
                compare(
                    "zone",
                    dict(meta, player=name, x=a["x"], y=a["y"]),
                    dict(zone=-1 if z is None else z),
                    dict(zone=cx.zone(*positions[name][:2])),
                )
                checks += 1
    assert {
        "live",
        "scrim",
        "snap40",
        "contact",
        "loose",
        "airborne",
        "freeze",
        "call",
    } <= tags
    print(
        "PARITY 100 snapshots and hashes, 100 apertures,",
        checks,
        "zones,",
        sorted(tags),
    )


def initial(row):
    h = row["speed"] * cos(row["elevation"])
    return (
        *row["point"],
        h * cos(row["azimuth"]),
        h * sin(row["azimuth"]),
        row["speed"] * sin(row["elevation"]),
    )


def independent_landing(row, rules):
    # RK4 comparison solution of the public ODE, independent of both stepping kernels.
    def f(y):
        drag = -rules["drag"] * sqrt(sum(a * a for a in y[3:]))
        return (*y[3:], drag * y[3], drag * y[4], drag * y[5] - 9.81)

    def step(x, k, h):
        return tuple(a + b * h for a, b in zip(x, k))

    y = initial(row)
    h = row["step"] / 10
    for _ in range(1000000):
        a = f(y)
        b = f(step(y, a, h / 2))
        c = f(step(y, b, h / 2))
        d = f(step(y, c, h))
        following = step(
            y, [(k + 2 * l + 2 * m + n) / 6 for k, l, m, n in zip(a, b, c, d)], h
        )
        floor = rules["diameter"] / 2
        if following[2] <= floor:
            t = (floor - y[2]) / (following[2] - y[2])
            return [u + t * (v - u) for u, v in zip(y[:3], following[:3])]
        y = following
    raise RuntimeError("RK4 horizon")


def native_freeze(port, hit):
    s, e = port.m.s, port.m.e
    s.phase = port.types.Phase.LIVE
    s.restart = None
    s.now = hit
    q = next(
        a
        for a in s.players.values()
        if a.active and a.team == "B" and a.role == "field"
    )
    q.x, q.y = 40, 45
    s.owner = e.possession.pp = e.possession.tc = e.rb.possession = "B"
    if not e.freeze(q.id):
        return None
    return q.freeze_until, q.immune_until


def spec():
    cx = _cx.Match(RULES)
    port = driver(F, 1).port
    for row in json.loads((ROOT / "tests/spec.json").read_text()):
        if row["kind"] == "freeze":
            keys = ("thaw_ms", "immunity_end_ms")
            thaw = row["hit"] + round(cx.rules["freeze_s"] * 1000)
            gold = (thaw, thaw + round(cx.rules["immunity_s"] * 1000))
            result = [t / 1000 for t in cx.freeze(row["hit"] * 1000)]
            previous = native_freeze(port, row["hit"])
        elif row["kind"] == "landing":
            keys = ("x", "y", "z")
            gold = independent_landing(row, cx.rules)
            result = cx.landing(
                *(row[k] for k in ("point", "speed", "elevation", "azimuth", "step"))
            )
            previous = ball_material.fly(
                initial(row),
                10,
                ball_material.params(port.config),
                port.m.s.ball.radius,
                True,
            )[0][:3]
        else:
            raise ValueError(row)
        compare(
            row["name"],
            row,
            dict(zip(keys, gold)),
            dict(zip(keys, result)),
            row.get("abs_metres", 0),
        )
        print(
            "SPEC",
            row["name"],
            "gold",
            gold,
            "CX",
            result,
            "Python comparison",
            previous,
        )


if __name__ == "__main__":
    {"SPEC": spec, "PARITY": parity}[sys.argv[1]]()
