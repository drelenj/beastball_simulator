"""Frozen scenarios for CX-2. Drive the same C++ integration in every trial."""

import csv, math, sys, statistics, hashlib, struct
from pathlib import Path
import _cx
from _cx import Rating as R
from engine.python.roster import import_v05, import_v06
from native import roster as old
from native.prism_registry import reflex_seconds

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("audit/native/cx/labs")
out.mkdir(exist_ok=True, parents=True)
match = _cx.Match("engine/rules/section13.txt")
p = match.standards
top = p["top"]
grid = [i / 10 for i in range(4, 11)]
pi = math.pi
tests = []


def check(name, ok):
    tests.append((name, "PASS" if ok else "MISS"))


def table(name, header, rows):
    with (out / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def close(x, g, tol=0.05):
    return abs(x / g - 1) <= tol


def trial(speed=1, acc=1, brake=1, ag=1, initial=0, r=1, reach=0, balance=1):
    return _cx.Trial(
        match,
        {
            R.Speed: speed,
            R.Acceleration: acc,
            R.Deceleration: brake,
            R.Agility: ag,
            R.Reaction: r,
            R.Reflex: r,
            R.Jump: r,
            R.Balance: balance,
        },
        initial,
        reach,
    )


def step(a, n=1, d=0, torso=None, gaze=0, drive=1, mode=0, jump=False):
    return a.advance(n, d, d if torso is None else torso, gaze, drive, mode, jump)


def speed(z):
    return math.hypot(*z[3:5])


# L1. The frozen Python map gives constant acceleration up to the speed cap.
records = []
samples = []
fixed = {}
for s in grid:
    for acc in grid:
        a = trial(s, acc)
        t90 = t50 = None
        for i in range(1, 12001):
            z = step(a)
            if i % 100 == 0:
                samples.append((s, acc, i, z[3], z[0]))
            if i == 1000:
                fixed[s, acc] = z[0]
            if t90 is None and z[3] >= top * s * 0.9:
                t90 = i / 1000
                d90 = z[0]
            if t50 is None and z[0] >= 50:
                t50 = i / 1000
            if t90 and t50 and i >= 1000:
                break
        v = old.speed_mps(s)
        b = old.acceleration(acc)
        records.append(
            [
                s,
                acc,
                t90,
                d90,
                t50,
                0.9 * v / b,
                (0.9 * v) ** 2 / (2 * b),
                math.sqrt(100 / b) if 100 * b <= v * v else 50 / v + v / (2 * b),
            ]
        )
        if s == acc == 1:
            check("L1 T90 and D90 ±5%", close(t90, 1.16) and close(d90, 15.8))
        if s == acc == 0.7:
            check("L1 50 m ±5%", close(t50, 3.70))
check(
    "L1 progress monotone at 1 s",
    all(
        fixed[v, s] > fixed[u, s] and fixed[s, v] > fixed[s, u]
        for s in grid
        for u, v in zip(grid, grid[1:])
    ),
)
table("sprint", "speed acceleration T90_s D90_m T50_s Py_T90 Py_D90 Py_T50", records)
table("paths", "speed acceleration ms v x", samples)
records = []
for f in [0.5, 1]:
    prev = float("inf")
    for r in grid:
        v = 22.35 * f
        a = trial(brake=r, initial=v)
        for i in range(1, 4001):
            z = step(a, drive=-1)
            if not speed(z):
                break
        assert z[0] < prev and speed(z) == 0
        prev = z[0]
        b = old.braking(r)
        records.append((f, r, i / 1000, z[0], v / b, v * v / (2 * b)))
check("L2 stop ±5% and monotone", close(i / 1000, 0.72) and close(z[0], 8.1))
table("brake", "fraction decel s m Py_s Py_m", records)
records = []


def cut(r, v, goal, follow):
    a = trial(ag=r, initial=v)
    for i in range(1, 9001):
        z = step(a, d=goal, torso=(0 if i == 1 else z[6]) if follow else goal)
        if i == 1:
            radius = v / abs(z[9])
        if abs(math.remainder(z[6] - goal, 2 * pi)) < 1e-10 and speed(z) >= 0.9 * v:
            break
    assert i < 9000
    return i, radius, z


for follow in (False, True):
    for r in grid:
        for f in [0.25, 0.5, 1]:
            for deg in [45, 90, 135, 180]:
                goal = math.radians(deg)
                v = 22.35 * f
                i, radius, z = cut(r, v, goal, follow)
                records.append(
                    [
                        "tangent" if follow else "anticipate",
                        r,
                        f,
                        deg,
                        radius,
                        i / 1000,
                        speed(z),
                        v * v / old.turning(r),
                        goal * v / old.turning(r),
                    ]
                )
                if follow and r == 1 and f == 1 and deg == 90:
                    check("L3 " + records[-1][0] + " quarter turn <1.2 s", i < 1200)
                if follow and f == 1 and r == 1 and deg == 90:
                    check("L3 curve radius ±5%", close(radius, 14.8))
table(
    "turn",
    "hips agility fraction degrees initial_radius_m cut_s exit_speed Py_radius Py_arc_s",
    records,
)


# L4 matched starting speed, follower behind, one cut then straight.
# One-sided at the 180-degree wrap. Report discrete crossing jitter.
near = []
for hips, r, f, deg, _, seconds, *rest in records:
    v = 22.35 * f

    def offset(speed_delta, angle_delta):
        return abs(
            cut(r, v + speed_delta, math.radians(deg + angle_delta), hips == "tangent")[
                0
            ]
            - round(1000 * seconds)
        )

    near.append(
        [
            hips,
            r,
            f,
            deg,
            max(offset(d, 0) for d in (-1e-6, 1e-6)),
            max(offset(0, d) for d in (-1e-6, 1e-6)),
        ]
    )
table(
    "continuity", "hips agility fraction degrees speed_change_ms angle_change_ms", near
)
check("L3 adjacent probes within one tick", max(max(row[-2:]) for row in near) <= 1)


def race():
    a, b = trial(0.6, 1), trial(1, 0.6)
    lead = 0
    cross = None
    for i in range(1, 5001):
        x = step(a)[0]
        y = step(b)[0]
        lead = max(lead, x - y)
        if y > x and cross is None:
            cross = y
        if y >= 25:
            return lead, cross, x, y


lead, cross, x, y = race()
check("L4 peak lead ≥0.5 and crossover 5–25 m", lead >= 0.5 and 5 <= cross <= 25)
check("L4 fast wins 25 m", x < y)
# A geometric contact here means reaching the other centre with one arm.
rows = list(import_v05(match, "audit/rosters/ratings-0.5-k10.xlsx"))
reach = statistics.median(row[19] / 2 for _, row, _ in rows)


def chase(gap, angle):
    v = top * 0.6
    a = trial(0.6, ag=1, initial=v)
    b = trial(1, ag=0.6, initial=v)
    lag = b.timing_us[2] // 1000
    d = 0
    minimum = gap
    for t in range(1, math.ceil(25000 / v) + 1):
        if minimum <= reach:
            return False, minimum
        za = step(a, d=angle, torso=0 if t == 1 else za[6])
        zb = step(b, d=d, torso=0 if t == 1 else zb[6])
        dx, dy = gap + za[0] - zb[0], za[1] - zb[1]
        if t >= lag:
            d = math.atan2(dy, dx)
        minimum = min(minimum, math.hypot(dx, dy))
    return minimum > reach, minimum


escape = []
for gap in range(1, 31):
    cases = [chase(gap, math.radians(angle)) for angle in [-135, -90, -45, 45, 90, 135]]
    escape.append(
        [gap, sum(int(k) for k, _ in cases) / len(cases), *[v for _, v in cases]]
    )
table("chase", "gap_m escape min_neg135 min_neg90 min_neg45 min45 min90 min135", escape)
clear = []
for i in range(1, 11):
    gap = i / 2
    for angle in [-135, -90, -45, 45, 90, 135]:
        escaped, minimum = chase(gap + reach, math.radians(angle))
        clear.append((gap, gap + reach, angle, int(escaped), minimum))
table("clear", "gap_m centre_m cut_deg escape min_centre_m", clear)
check("L4 at least one escape at every clear gap 0.5–5 m",
      all(any(r[3] for r in clear[i:i+6]) for i in range(0,60,6)))
table(
    "race",
    "max_lead_m crossover_m quick_m fast_m touch_radius_m",
    [[lead, cross, x, y, reach]],
)

facing = []
timing = []
leaps = []
for r in grid:
    a = trial(ag=r, initial=top)
    hip = head = None
    peakT = peakG = 0
    for i in range(1, 1201):
        z = step(a, torso=pi, gaze=pi)
        peakT = max(peakT, abs(z[10]))
        peakG = max(peakG, abs(z[11]))
        if abs(abs(z[7]) - pi) < 1e-10 and not hip:
            hip = i
        if abs(abs(z[8]) - pi) < 1e-10 and not head:
            head = i
    assert (
        hip
        and head
        and z[6] == 0
        and peakT <= math.radians(570 * r) + 1e-10
        and peakG <= math.radians(950) + 1e-10
    )
    back = step(trial(speed=r, ag=r), 6000, torso=pi, mode=1)[3]
    shuffle = step(trial(speed=r, ag=r), 6000, torso=pi / 2, mode=2)[3]
    assert close(back, top * r * 0.6, 0.001) and close(shuffle, top * r * 0.5, 0.001)
    facing.append(
        [r, hip, head, math.degrees(peakT), math.degrees(peakG), back, shuffle]
    )
    delay, cadence, response, latest = [n // 1000 for n in trial(r=r).timing_us]
    assert (
        abs(latest - 126 * (1 - r)) <= 0.5
        and abs(cadence - 189 * (1 + 0.4 * (0.7 - r))) <= 0.5
        and abs(response - 107 * (1 + 0.4 * (0.7 - r))) <= 0.5
    )
    timing.append(
        [
            r,
            delay,
            cadence,
            response,
            latest,
            22.35 * cadence / 1000,
            22.35 * delay / 1000,
            round(300 * (1 + 0.4 * (0.7 - r))),
            200,
            reflex_seconds(r) * 1000,
        ]
    )
    if r == 0.7:
        check(
            "L6 distances ±5% and rounded clocks",
            close(22.35 * cadence / 1000, 4.2) and close(22.35 * delay / 1000, 1.4),
        )
    for v in (0, top * r):
        h = match.geometry(0)[1]
        a = trial(initial=v, r=r, reach=h)
        apex = 0
        for i in range(1, 1501):
            z = step(a, jump=i == 1)
            if i == 1:
                vz = z[5] + p["gravity"] / 1000
            if z[2] > apex:
                apex = z[2]
                hand = z[12]
            if z[2] == 0:
                break
        assert (
            abs(hand - h - apex) < 1e-10
            and abs(z[3] - v) < 1e-10
            and abs(apex - 3 * r) < 0.00001
            and z[2] == 0
        )
        leaps.append(
            [r, v, vz, apex, i / 1000, hand, 1.3 * r, math.sqrt(2 * 9.81 * 1.3 * r)]
        )
check("L5 rates and independent gaze, modes ±0.1%", True)
check(
    "L8 height ±3%, speed ±0.1 m/s, duration ±10 ms",
    close(apex, 3, 0.03) and abs(vz - 14.2) <= 0.1 and abs(i - 840) <= 10,
)
table("leap", "jump vx vz apex airborne_s hand Py_jump Py_equiv_vz", leaps)
table("facing", "rating hip_ms head_ms peak_torso peak_gaze back shuffle", facing)
table(
    "timing",
    "rating sense_ms cadence_ms reaction_ms reflex_lead_ms cadence_m delay_m Py_cadence Py_delay Py_reflex",
    timing,
)
body = []
for i, (uid, row, r) in enumerate(rows):
    eye, h, com, sh, hip = match.geometry(i)
    assert (
        match.rating(i, R.Deceleration) == row[30] / 100
        and row[30] == (row[29] + row[31] + 1) // 2
    )
    assert match.rating(i, R.Archery) is None and match.rating(i, R.Suppression) is None
    body.append(
        [
            uid,
            row[15],
            row[22],
            h,
            h / row[22] - 1,
            eye / row[15],
            sh,
            hip,
            com,
            0.72 * row[15],
        ]
    )
check(
    "L7 712 bodies reach ±2% and eye .90–.95 H",
    len(body) == 712 and all(abs(r[4]) <= 0.02 and 0.9 <= r[5] <= 0.95 for r in body),
)
for height in (1.82, 3.66):
    try:
        match.add("X:t", "X", "KPR", {}, height, height / 2, height, 100)
    except ValueError:
        pass
    else:
        raise AssertionError("height")
table(
    "body",
    "id H measured derived relative_error eye_ratio shoulder hip com Py_eye_m",
    body,
)
table("gates", "target verdict", tests)
print(tests, lead, cross, escape[:5], timing[3])

# Reference signature uses C++ doubles directly, including actual authored rosters.
digest = hashlib.sha256()
for i, (uid, row, r) in enumerate(rows):
    a = _cx.Trial(match, r, 0, match.geometry(i)[1])
    digest.update(uid.encode())
    digest.update(struct.pack("<5d", *match.geometry(i)))
    digest.update(struct.pack("<4q", *a.timing_us))
    for n, goal, jump in [
        (400, 0, False),
        (250, 1, False),
        (300, 1, True),
        (800, 0, False),
    ]:
        digest.update(struct.pack("<13d", *step(a, n, goal, jump=jump)))
(out / "roster.txt").write_text(digest.hexdigest() + "\n")
print("roster", digest.hexdigest())

# Check the specialist adapter without changing the frozen L7 workbook.
specialists = _cx.Match("engine/rules/section13.txt")
loaded = list(import_v06(specialists,"audit/rosters/ratings-0.6-k10.xlsx"))
abilities = {R.Archery,R.Suppression,R.Disruption,R.BowAccuracy}
assert len(loaded)==712
assert sum(abilities <= row.keys() for _,_,row in loaded)==65
assert all(len(abilities & row.keys()) in (0,4) for _,_,row in loaded)
