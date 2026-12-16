"""The RB-3.52 grid, common trials and release errors. Observe delivered estimates separately."""

from collections import Counter
from math import hypot, sqrt
from pathlib import Path
import sys
from native import gaze, roster
from audit.native.atlas52 import lab as prior
from audit.native.atlas52.observe import save

ROOT = Path(__file__).parent
ARMS = ("gaze", "pitch")
GRID = prior.GRID
START = prior.START


class Lab(prior.Lab):
    extra_switches = ("gaze",)

    def start_eye(self, p, k, d):
        p.gaze.clear()
        self.long = d >= 60 - 1e-8
        if self.long:
            self.closest = (float("inf"), None)
            self.seen = {}
            self.commands = []
            for f in p.frames[k.id]:
                self.sighting(f.ball_course, None)

    def sighting(self, c, b):
        if c:
            last = next(reversed(self.seen), None)
            dt = c.captured_ms - last if last is not None else None
            self.seen[c.captured_ms] = (
                len(self.seen) + 1,
                dt,
                (b.vx, b.vy, b.vz) if b else None,
            )

    def watch(self, p, intent, c):
        gaze.request(p, intent)
        if self.long:
            kind = getattr(intent.auxiliary, "kind", intent.kind)
            self.commands.append(
                (
                    p.m.s.now - START,
                    kind,
                    c.captured_ms if c else None,
                    (c.vx, c.vy, c.vz) if c else None,
                )
            )

    def update_eye(self, p, now, ms):
        actor = next(iter(p.m.s.players.values()))
        if actor.id in p.gaze:
            p.gaze[actor.id].advance(actor, now, now + ms)

    def passage(self, now, ms, k, start, a, b):
        launch = getattr(k, "c4c_launch", None)
        off = launch["off"] if launch else (0.0, 0.0, 0.62 * k.a.height)
        dx = [x - y - z for x, y, z in zip(a, start, off)]
        dv = [x - y - z - d for x, y, z, d in zip(b, (k.x, k.y, k.z), off, dx)]
        f = min(
            1.0,
            max(
                0.0,
                -sum(x * v for x, v in zip(dx, dv))
                / max(1e-15, sum(v * v for v in dv)),
            ),
        )
        gap = hypot(*(x + f * v for x, v in zip(dx, dv)))
        self.closest = min(self.closest, (gap, now - START + ms * f))

    def goal(self, i):
        gap, at = self.closest
        first = next((t for t, kind, _, _ in self.commands if kind == "save"), None)
        moving = any(
            t <= at and v and hypot(*v) > 0 and stamp > START
            for t, _, stamp, v in self.commands
        )
        code = (
            "reach"
            if first is not None and first <= at
            else "late_intent"
            if first is not None
            else "no_crossing"
            if moving
            else "no_belief"
        )
        deliveries = []
        used = set()
        for t, kind, stamp, v in self.commands:
            if stamp is None or stamp <= START or stamp in used:
                continue
            used.add(stamp)
            n, dt, true = self.seen[stamp]
            deliveries.append([t, stamp - START, n, dt, *v, *true])
        return [i, code, at, self.p.m.c4c_reach(self.k) - gap, first, deliveries]

    def run_cell(self, j, n=200):
        power, accuracy, d, bearing, fraction, level, start = GRID[j]
        dy = d * 0.4 if bearing == "wide" else 0.0
        origin = (sqrt(d * d - dy * dy), 50 + dy, self.z)
        speed = roster.max_throw_speed(power) * fraction
        sol = (
            prior.high_arc(origin, speed, self.P)
            if level == "lob"
            else prior.bm.launch_for(
                origin, (0, 50, 0.4 if level == "flat" else 1.5), speed, self.P
            )
        )
        assert sol
        result = {}
        for returning in (False, True):
            for arm in ARMS:
                goals = []
                counts = Counter()
                for i in range(n):
                    seed = 52000000 + j * 1000 + i
                    v = prior.delivery(
                        sol[0], accuracy, self.touch, seed, arm == "pitch"
                    )
                    on = prior.hit((*origin, *v), self.P, self.radius)
                    reason, goal = self.trial(
                        origin, v, seed, start, False, returning=returning
                    )
                    counts[reason] += 1
                    counts["target"] += on
                    counts["goal"] += goal
                    contacted = reason in ("body", "secure", "parry")
                    counts["save"] += on and contacted and not goal
                    counts["redirected_in"] += goal and contacted
                    if d >= 60 and goal and not contacted:
                        goals.append(self.goal(i))
                result[arm + ("_back" if returning else "")] = dict(
                    counts=counts, untouched=goals
                )
        return result


def shard(lane):
    lab = Lab()
    rows = {}
    for j in range(lane, len(GRID), 80):
        rows[j] = lab.run_cell(j)
        print(j, flush=True)
    save(ROOT / "lab" / f"{lane}.gz", rows)


if __name__ == "__main__":
    shard(int(sys.argv[1]))
