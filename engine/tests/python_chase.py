"""Comparison only. Run isolated FINAL5 propulsion with the L4 stimulus."""

from types import SimpleNamespace
import math
import csv
from pathlib import Path
from native import roster
from engine.tests.harness import driver, F

folder = Path("audit/native/cx/labs")
with (folder / "race.csv").open() as f:
    radius = float(next(csv.DictReader(f))["touch_radius_m"])
# Isolate propulsion from contacts and field-edge steering. Use a distant aim.
m = driver(F, 1).port.m
m.c3_cache = {}


def athlete(name, speed, acc, ag, v=0):
    m.c3_cache[name] = (roster.speed_mps(speed), 0, [])
    skills = SimpleNamespace(
        acceleration=roster.acceleration(acc),
        braking=roster.braking(ag),
        turning=roster.turning(ag),
    )
    return SimpleNamespace(id=name, a=skills, fatigue=1.0, x=0.0, y=0.0, vx=v, vy=0.0)


def advance(p, d):
    p.target = (p.x + 100 * math.cos(d), p.y + 100 * math.sin(d))
    u, v = p.vx, p.vy
    m.c3_desired(p, 0.001, False, None)
    p.x += (u + p.vx) / 2000
    p.y += (v + p.vy) / 2000


def race():
    a = athlete("a", 0.6, 1, 1)
    b = athlete("b", 1, 0.6, 1)
    cross = None
    lead = 0
    for i in range(10000):
        advance(a, 0)
        advance(b, 0)
        lead = max(lead, a.x - b.x)
        if b.x > a.x and cross is None:
            cross = b.x
        if b.x >= 25 and cross is not None:
            return lead, cross
    raise AssertionError("no crossover within horizon")


def chase(gap, angle):
    v = roster.speed_mps(0.6)
    a = athlete("a", 0.6, 1, 1, v)
    b = athlete("b", 1, 1, 0.6, v)
    d = 0
    for i in range(math.ceil(25000 / v)):
        if math.hypot(gap + a.x - b.x, a.y - b.y) <= radius:
            return False
        advance(a, angle)
        advance(b, d)
        # Same imposed 94 ms delay for comparison. Native has no separate onset.
        if i + 1 >= 94:
            d = math.atan2(a.y - b.y, gap + a.x - b.x)
    return math.hypot(gap + a.x - b.x, a.y - b.y) > radius


with (folder / "python_chase.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    lead, cross = race()
    print(lead, cross)
    w.writerow(["gap_m", "escape", "race_lead", "race_crossover"])
    for gap in range(1, 31):
        w.writerow(
            [
                gap,
                sum(chase(gap, math.radians(a)) for a in [-135, -90, -45, 45, 90, 135])
                / 6,
                lead,
                cross,
            ]
        )
