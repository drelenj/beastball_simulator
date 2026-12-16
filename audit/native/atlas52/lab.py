"""Isolated one-shot trials, never installed on a match config."""

from copy import copy, deepcopy
from dataclasses import replace
from itertools import product
from math import sqrt, hypot, radians, atan2, sin, cos, ceil
from collections import Counter
import random, sys, time
from native import cognition, roster, individuation as ind
from native.geometry import goal_section
from native.rulebook.scoring_audit import new_flight
from audit.native.lab43.median import build
from audit.native.soak.run import CONTACT_SWITCHES
from .observe import ROOT, bm, save

ARMS = ("baseline", "pitch", "course")
GRID = list(
    product(
        (0.4, 0.7, 1.0),
        (0.4, 0.7, 1.0),
        range(10, 101, 10),
        ("central", "wide"),
        (0.5, 1.0),
        ("flat", "mid", "lob"),
        ("position", "line"),
    )
)
START = 60000


def plane(st, material, radius, gx=0, *, whole=True):
    """Unopposed crossing (including rebound off turf), at the ball solver resolution."""
    limit = gx + (radius if gx else -radius) if whole else gx
    for _ in range(6000):
        old = st
        st = bm.fly(old, 0.005, material, radius)[0]
        if (old[0] - limit) * (st[0] - limit) <= 0 and st[0] != old[0]:
            f = (limit - old[0]) / (st[0] - old[0])
            return tuple(old[i] + f * (st[i] - old[i]) for i in (1, 2))
        if (
            not -radius <= st[0] <= 100 + radius
            or not -radius <= st[1] <= 100 + radius
            or hypot(st[3], st[4]) < 1e-8
        ):
            break


def hit(st, material, radius, gx=0):
    yz = plane(st, material, radius, gx)
    return bool(yz and goal_section(*yz, radius))


def delivery(v, accuracy, touch, seed, pitch):
    rng = random.Random(seed)
    v = ind.delivery_velocity(v, touch, rng.uniform(-1.0, 1.0))
    speed = hypot(*v)
    width = sqrt(3) * roster.throw_error_base_deg(accuracy) * speed / 67
    v = ind.yaw_velocity(v, rng.uniform(-width, width))
    if pitch:
        elev = atan2(v[2], hypot(*v[:2])) + radians(rng.uniform(-width, width))
        h = speed * cos(elev) / hypot(*v[:2])
        v = (v[0] * h, v[1] * h, speed * sin(elev))
    return v


def corrected(c, dt, drag):
    # Two noisy sightings give interval-mean speed. Advance it half an
    # interval under the public acceleration, not from the true velocity.
    f = 1 - 0.5 * dt * drag * hypot(c.vx, c.vy, c.vz)
    return replace(c, vx=c.vx * f, vy=c.vy * f, vz=c.vz * f - 9.81 * dt * 0.5)


def high_arc(origin, speed, material):
    """High branch to mid-mouth, for the lab only. Bisect descending range."""
    from math import pi

    d = hypot(origin[0], 50 - origin[1])

    def distance(theta):
        z = origin[2]
        v = sin(theta) * speed
        h = cos(theta) * speed
        x = 0.0
        step = bm.SUB_S
        for i in range(6000):
            k = material[0] * hypot(h, v)
            ax, az = -k * h, -9.81 - k * v
            dx, dz = (h + ax * step / 2) * step, (v + az * step / 2) * step
            if dz < 0 and z + dz <= 1.5:
                return x + dx * (1.5 - z) / dz
            x += dx
            z += dz
            h += ax * step
            v += az * step
        raise RuntimeError("arc exceeded vacuum flight bound")

    lo, hi = pi / 4, pi / 2
    if distance(lo) < d:
        return None
    for _ in range(32):
        theta = (lo + hi) * 0.5
        if distance(theta) > d:
            lo = theta
        else:
            hi = theta
    h = speed * cos(theta)
    return ((-origin[0] * h / d, (50 - origin[1]) * h / d, speed * sin(theta)),)


class Lab:
    extra_switches = ()

    def __init__(self):
        self.p = p = (
            build(
                1, switches=(*CONTACT_SWITCHES, "read_handoff", "read_staging_stride", *self.extra_switches)
            )
            .create(record=False)
            .port
        )
        s = p.m.s
        self.P = bm.params(p.config)
        self.k = k = next(
            a
            for a in s.players.values()
            if a.active and a.role == "keeper" and s.ends[a.team] == 0
        )
        shooter = next(a for a in s.players.values() if a.active and a.role == "field")
        self.touch = shooter.native_individual["touch"]
        self.z = shooter.hand_height
        self.lat = p.config.latency_ms
        self.interval = p.decision_interval_ms(k.id)
        self.radius = s.ball.radius
        s.phase = p.types.Phase.LIVE
        s.restart = None
        s.players = {k.id: k}
        self.initial = deepcopy(p.m.e.possession)

    def trial(
        self, origin, v, seed, start, prototype, verbose=False, *, returning=False
    ):
        p = self.p
        m = p.m
        m.e.possession = deepcopy(self.initial)
        s = m.s
        assert s.phase == p.types.Phase.LIVE and s.restart is None
        k = copy(self.k)
        # Stress test: retain the heading of a prior run back towards the line.
        # A deliberate turn to face the field at set recovers baseline exactly.
        if returning:
            k.facing = (-1.0, 0.0)
        s.players[k.id] = k
        x, y, _ = origin
        d = hypot(x, y - 50)
        depth = min(4.0, max(1.0, 0.25 * (x if d <= 40 else d)))
        k.x, k.y = (
            (depth, 50 + (y - 50) * depth / (max(1, x) if d <= 40 else d))
            if start == "position"
            else (0.0, 50.0)
        )
        k.z = k.vx = k.vy = k.vz = 0.0
        k.target = k.x, k.y
        k.next_action = k.next_decision = 0
        s.now = START
        b = new_flight(p, origin, v)
        m.seen_version = -1
        m.seen_from = START
        m.pass_signal = (None, -1)
        m.rng["ball"].seed(seed + 1)
        p.streams[k.id].seed(seed + 2)
        p.observation_count = 0
        for cache in (
            p.keeper_intents,
            p.memory,
            p.frames,
            p.history,
            p.core_track_cache,
            p.reflex_observations,
            p.course_beliefs,
        ):
            cache.clear()
        p.capture(START - self.lat, [k.id])
        p.capture(START, [k.id])
        if p.voluntary_gaze:
            self.start_eye(p, k, d)
        next_dec = next_sample = START + 100
        formed = launched = False
        prev = START
        intervals = {}
        while s.now < START + 30000:
            now = s.now
            if now >= next_sample:
                p.capture(now, [k.id])
                c = p.frames[k.id][-1].ball_course
                if p.voluntary_gaze and self.long:
                    self.sighting(c, b)
                if c:
                    intervals[now] = (now - prev) * 0.001
                    prev = now
                    if now == START + 100:
                        p.reflex_observations[k.id] = replace(c, delivered_ms=now)
                next_sample = now + p.config.sense_ms
            if now >= next_dec:
                view, belief = p.view(k.id, now)
                c = belief.ball_course
                if prototype and c and c.captured_ms in intervals:
                    c = corrected(c, intervals[c.captured_ms], self.P[0])
                    view = replace(view, ball_course=c)
                    belief = replace(belief, ball_course=c)
                intent, _ = cognition.decide(view, belief)
                if p.voluntary_gaze:
                    self.watch(p, intent, c)
                p.keeper_intents[k.id] = intent
                k.native_keeper_course_ms = c.captured_ms if c else None
                formed |= getattr(intent.auxiliary, "kind", intent.kind) == "save"
                if verbose:
                    print(
                        now,
                        getattr(intent.auxiliary, "kind", intent.kind),
                        k.x,
                        k.y,
                        b.x,
                        b.y,
                        b.z,
                    )
                next_dec = now + self.interval
            targets = {}
            p.keeper_motor(targets)
            launched |= bool(getattr(k, "c4c_launch", None))
            old = {k.id: (k.x, k.y, k.z)}
            ms = min([100] + [ceil(t - now) for t in m.c4c_due() if t > now])
            m.c3_move(ms, targets)
            if s.phase != p.types.Phase.LIVE:
                # In particular, a long rebound can draw a zone whistle
                # during C3. Discard the entire dead port before the next seed.
                reason = s.restart.reason
                self.__init__()
                return reason, False
            if p.voluntary_gaze:
                self.update_eye(p, now, ms)
                before = b.x, b.y, b.z
            events = m.advance_ball(ms, old)
            if p.voluntary_gaze and self.long:
                self.passage(now, ms, k, old[k.id], before, (b.x, b.y, b.z))
            if b.z <= b.radius and not hypot(b.vx, b.vy):
                return "stopped", False
            if events:
                ev = min(events, key=lambda e: (e.at, e.kind != "goal"))
                if verbose:
                    print(ev)
                if ev.kind == "touch":
                    out = (*ev.data["ball_point"], *ev.data["velocity"])
                    return ev.data["c4c_kind"], hit(out, self.P, b.radius)
                if ev.kind == "acquire":
                    return "secure", False
                if ev.kind != "goal" or ev.data["defending"] != k.team:
                    return ev.kind if ev.kind != "goal" else "boundary", False
                return (
                    "launch_miss"
                    if launched
                    else "save_no_touch"
                    if formed
                    else "no_save"
                ), True
            s.now += ms
        return "limit", False

    def cell(self, j, n=200, verbose=False, *, returning=False):
        power, accuracy, d, angle, fraction, level, start = GRID[j]
        y = d * 0.4 if angle == "wide" else 0.0
        origin = (sqrt(d * d - y * y), 50 + y, self.z)
        z = {"flat": 0.4, "mid": 1.5, "lob": 2.6}[level]
        speed = roster.max_throw_speed(power) * fraction
        sol = (
            high_arc(origin, speed, self.P)
            if level == "lob"
            else bm.launch_for(origin, (0, 50, z), speed, self.P)
        )
        result = {}
        for arm in ("returning",) if returning else ARMS:
            counts = Counter()
            if sol:
                for i in range(n):
                    seed = 52000000 + j * 1000 + i
                    v = delivery(sol[0], accuracy, self.touch, seed, arm == "pitch")
                    on = hit((*origin, *v), self.P, self.radius)
                    reason, goal = self.trial(
                        origin,
                        v,
                        seed,
                        start,
                        arm == "course",
                        verbose,
                        returning=returning,
                    )
                    counts[reason] += 1
                    counts["target"] += on
                    counts["goal"] += goal
                    counts["save"] += (
                        on and not goal and reason in ("body", "parry", "secure")
                    )
                    counts["redirected_in"] += goal and reason in ("body", "parry")
            else:
                counts["no_solution"] = n
            result[arm] = counts
        return result


def shard(idx, count, n=200, returning=0):
    l = Lab()
    start = time.monotonic()
    rows = {}
    for j in range(idx, len(GRID), count):
        rows[j] = l.cell(j, n, returning=returning)
        print(idx, j, round(time.monotonic() - start, 2), flush=True)
    save(ROOT / ("heading" if returning else "lab") / f"{idx}.gz", rows)


if __name__ == "__main__":
    shard(*map(int, sys.argv[1:]))
