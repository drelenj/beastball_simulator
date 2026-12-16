"""RB-3.51. One terminal expectation per distinct motor option.

Only the carrier's observation and the immutable public table enter here.
There is no extra RNG, trainer, truth observer or score-dependent adjustment.
"""

from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
from math import erf, hypot, sqrt
from pathlib import Path
from types import MappingProxyType
import json

from . import cognition_rb3 as rb, contact_layer as contact, paired_policy as policy
from . import throw_search as search, ladder, read_handoff as rh
from .turnovers import projected, boundary_risk
from .prism_registry import clarity_sd, forecast_factor

TABLE_SHA = "8d8acae60eab1946eec538d1a287f1ad7276a11062b225787b59a2a7079e0ee9"


@lru_cache(1)
def knowledge():
    data = (Path(__file__).resolve().parents[1] / "audit/native/atlas51/epv.json").read_bytes()
    assert sha256(data).hexdigest() == TABLE_SHA
    doc = json.loads(data)
    assert doc["schema"] == "beastball-epv/1"
    result = {}
    for k, (_, _, _, value) in doc["rows"].items():
        kind, *indices = k.split(":")
        result[kind, *map(int, indices)] = value
    return MappingProxyType(result)


def bracket(x, centres):
    for i, right in enumerate(centres):
        if x <= right:
            if i == 0:
                return 0, 0, 0.0
            return i - 1, i, (x - centres[i - 1]) / (right - centres[i - 1])
    return i, i, 0.0


def lookup(x, y, count, ms, kind="live"):
    """Attack-relative x and field y. Interpolate between bin centres."""
    if ms <= 0 or count >= 3:
        return -lookup(max(40.0, 100.0 - x), y, 0, 30000, "scrim")
    table = knowledge()
    u = min(19.0, max(0.0, x / 5 - 0.5))
    i = int(u)
    j = min(19, i + 1)
    a, b, w = bracket(abs(y - 50.0), (7.5, 22.5, 40.0))
    t = min(1.0, max(0.0, (ms - 5000) / 15000))

    def width(k):
        def row(z):
            return (1 - u + i) * table[kind, count, k, z, i] + (u - i) * table[kind, count, k, z, j]

        return (1 - w) * row(a) + w * row(b)

    return (1 - t) * width(0) + t * width(1)


def outside(spot, through=None):
    """First field edge along the ray, or the nearest edge for body-outs."""
    x, y = spot
    dx, dy = (0, 0) if through is None else (x - through[0], y - through[1])
    if dx or dy:

        def at(q, v):
            return ((100.0 if v > 0 else 0.0) - q) / v if v else float("inf")

        t = min(at(x, dx), at(y, dy))
        return x + t * dx, y + t * dy
    return min(((0.0, y), (100.0, y), (x, 0.0), (x, 100.0)), key=lambda p: hypot(x - p[0], y - p[1]))


def chance(margin, sd):
    return 0.5 * (1.0 + erf(margin / (sqrt(2.0) * max(1e-9, sd))))


def expectation(branches):
    assert abs(sum(p for p, v in branches.values()) - 1) < 1e-7
    return sum(p * v for p, v in branches.values())


class Values:
    expectation = staticmethod(expectation)

    def __init__(self, v, tracks):
        self.v = v
        self.here = (v.x, v.y)
        self.opp = policy.opponents(v, tracks)
        self.mates = {p.entity: p for p in tracks if p.team == v.team}
        self.ratings = dict(v.registry_ratings)
        self.skill = dict(v.own_skills)
        self.sd = clarity_sd(self.ratings.get("clarity", 0.7))
        self.interval = (
            round(v.core_decision_ms * (1 + 0.4 * (0.7 - self.ratings.get("reaction", 0.7)))) / 1000
        )
        self.reaches = dict(v.body_reach)
        self.count = v.signals.tackle_count
        self.clock = v.signals.possession_ms
        self.mass = v.ladder_data[5]
        self.catching = dict(v.ladder_data[4])
        self.keeper = next((o for o in self.opp if o.role == "keeper"), None)
        self.finish = v.ladder_data[1]
        self.shot_states = {}
        self.loose_probability = None

    def x(self, spot):
        return (spot[0] - self.v.own_goal_x) * self.v.attack_sign

    def own(self, spot, t, tackle=False):
        return lookup(
            self.x(spot),
            spot[1],
            self.count + int(tackle),
            self.clock - 1000 * t,
            "scrim" if tackle else "live",
        )

    def lost(self, spot, out=False):
        x, y = 100 - self.x(spot), spot[1]
        if out and (x < 0.001 or x > 99.999) and abs(y - 50) < self.v.zone_radius:
            y = 50 + self.v.zone_radius
        return -lookup(x, y, 0, 30000, "toss" if out else "live")

    def uncertainty(self, track, t, called=False):
        """Sensor error, stale-frame displacement and unknown acceleration.
        A known route removes only the future change-of-heading component.
        """
        age = max(0.0, (self.v.delivered_ms - track.captured_ms) / 1000) if track else 0.0
        speed = hypot(track.vx, track.vy) if track else 0.0
        stale = speed * age * (1 - forecast_factor(self.ratings.get("instinct", 0.7)))
        drift = (
            0.0
            if called
            else (0.5 * rb.TYPICAL_ACCEL * t * t + speed * t)
            * (1 - forecast_factor(self.ratings.get("anticipation", 0.7)))
        )
        return hypot(self.sd, stale, drift)

    def race(self, spot, actors):
        # Same reach discs and closing / braking / acceleration race as free_run_m.
        return min(
            (
                rb.typical_time_to(p, *spot, self.reaches.get(p.entity, self.v.body.reach), self.v)
                for p in actors
            ),
            default=float("inf"),
        )

    def loose(self, spot, t):
        a = min(
            self.race(spot, self.mates.values()),
            rb.time_to_cover(self.v, hypot(spot[0] - self.v.x, spot[1] - self.v.y)),
        )
        b = self.race(spot, self.opp)
        # Independent competing arrival rates, equal odds at identical ETAs.
        p = 1.0 if b == float("inf") else b / (a + b) if a + b else 0.5
        self.loose_probability = p
        return p * self.own(spot, t + a) + (1 - p) * self.lost(spot)

    def secured(self, target, speed, miss):
        cap = ladder.catch_capacity(self.catching.get(target, 0.7), miss, self.mass, self.v.paired_fixes)
        if cap <= 0:
            return 0.0
        return 1 / (1 + (0.5 * self.mass * speed * speed / cap) ** ladder.catch_exponent(self.v.paired_fixes))

    def reception(self, mate, spot, t):
        # Value room only over one personal decision interval, in the believed heading.
        v = self.v
        eta = self.race(spot, self.opp)
        room = max(0.0, min(self.interval, eta - t))
        vx, vy = (mate.vx, mate.vy) if mate else (0.0, 0.0)
        after = tuple(max(0.0, min(100.0, p + speed * room)) for p, speed in zip(spot, (vx, vy)))
        risk = chance(t + self.interval - eta, self.uncertainty(mate, t) / rb.TYPICAL_TOP)
        return risk, self.own(spot, t, True), self.own(after, t + room)

    def transfer(self, intent, speed, called):
        v = self.v
        mate = self.mates.get(intent.target)
        aim = intent.aim or self.here
        x, y = aim
        dx, dy = x - v.x, y - v.y
        d = hypot(dx, dy)
        reach = self.reaches.get(intent.target, v.body.reach)
        if intent.kind == "handoff":
            t = rh.exchange_seconds(v)
            if intent.technique == "read_handoff":
                t = min(t, max(0, intent.wait_ms) / 1000)
            if mate:
                aim = projected(mate, v, t)
            dz = 0.62 * (v.body.height - dict(v.body_height).get(intent.target, v.body.height)) + v.body.z
            gap = hypot(aim[0] - v.x - v.body.vx * t, aim[1] - v.y - v.body.vy * t, dz)
            rel = hypot(v.body.vx - mate.vx, v.body.vy - mate.vy) if mate else speed
            margin = v.body.reach + reach - gap
            within = chance(margin + rb.SHOT_BALL_R_M, self.uncertainty(mate, t, called))
            security = self.secured(intent.target, rel, max(0.0, -margin) / rb.SHOT_BALL_R_M)
            caught = within * security
            risk, tackled, free = self.reception(mate, aim, t)
            return dict(
                complete=(caught * (1 - risk), free),
                immediate_tackle=(caught * risk, tackled),
                rejected=(1 - within, self.protect(t)),
                drop=(within * (1 - security), self.loose(aim, t)),
            )
        detail = []
        margin = policy.arrival_clearance(v, aim, speed, intent.height, self.opp, witness=detail)
        defender, f, t_cross, flight = detail or (None, 0.5, d / (2 * speed), d / speed)
        t = rb.release_time_s(v) + flight
        error = search.miss_width(v, d, speed)
        width = hypot(error, self.uncertainty(mate, t, called))
        p_int = chance(-margin, hypot(self.uncertainty(defender, t_cross), error * f)) if self.opp else 0.0
        intercept = v.x + dx * f, v.y + dy * f
        # Evaluate the receiver at this launch's ETA, not the nominal launch.
        lead = projected(mate, v, t) if mate else aim
        offset = hypot(x - lead[0], y - lead[1])
        coverage = search.coverage(reach, width) * chance(reach - offset, width)
        secure = self.secured(intent.target, speed, 0.4)
        catch = (1 - p_int) * coverage * secure
        drop = (1 - p_int) * coverage * (1 - secure)
        missed = (1 - p_int) * (1 - coverage)
        edge = outside(aim, self.here)
        # A miss can reach the plane before touching down. At catch height
        # its remaining horizontal flight is approximated by free fall.
        run = speed * sqrt(2 * intent.height / policy.GRAVITY)
        p_out = chance(run - hypot(edge[0] - x, edge[1] - y), width)
        risk, tackled, free = self.reception(mate, aim, t)
        loose = self.loose(aim, t)
        return dict(
            target=(catch * (1 - risk), free),
            immediate_tackle=(catch * risk, tackled),
            interception=(p_int, self.lost(intercept)),
            drop=(drop, loose),
            out=(missed * p_out, self.lost(edge, True)),
            loose=(missed * (1 - p_out), loose),
        )

    def shot(self, aim, z, speed, lane, keeper, radius, error, time):
        v = self.v
        distance = hypot(aim[0] - v.x, 50 - v.y)
        pts = ladder.release_points(v, distance)
        on = search.coverage(radius, error)
        width = hypot(error, self.uncertainty(self.keeper, time))
        save = chance(-keeper, width) if self.keeper else 0.0
        block = chance(-lane, width) if any(p.role == "field" for p in self.opp) else 0.0
        reach = self.secured(None, speed, 0.4)
        key = aim, time
        if key not in self.shot_states:
            self.shot_states[key] = (
                self.loose(aim, time),
                self.lost(aim),
                self.lost(aim, True),
                self.loose_probability,
            )
        loose, lost, miss, self.loose_probability = self.shot_states[key]
        clean = (1 - block) * on
        return dict(
            goal=(clean * (1 - save), pts),
            control=(clean * save * reach, lost),
            rebound=(clean * save * (1 - reach), loose),
            block=(block, loose),
            miss=((1 - block) * (1 - on), miss),
        )

    def contact_odds(self, defender, eta, move):
        """Relative drive odds, plus Pocket C3a strip hazard over one interval."""
        v = self.v
        own = hypot(v.body.vx, v.body.vy)
        closing = max(0.0, rh.toward(defender, self.here) + own)
        weight = v.own_mass_kg or contact.DEFAULT_MASS_KG
        power = weight * (0.5 + 0.5 * self.skill.get("strength", 0.7)) * (1 + 0.04 * own)
        opposition = contact._est_mass(v, defender) * 0.85 * (1 + 0.03 * closing)
        balance = self.skill.get("balance", 0.7) * (1 - min(1.0, v.own_balance_load))
        if move in ("dodge", "evade", "juke", "spin"):
            plant = min(1.0, eta / contact.DODGE_MIN_ETA_S)
            escape = plant * self.skill.get("agility", 0.7)
        elif move == "stiff_arm":
            escape = balance * self.skill.get("stiff_arm", 0.7)
        elif move == "brace":
            escape = 0.0
        else:
            escape = power / (power + opposition) * balance
        # Typical opponent technique, never the tackler's hidden rating.
        rate = 0.12 * 0.7 * (1 - 0.6 * self.skill.get("ball_handling", 0.7))
        # Same hazard modifier as the contact-layer patch in substrate.py.
        exposure = self.interval * (0.35 if move == "brace" else 1.0)
        if move == "stretch":
            exposure *= 1 + 3 * (1 - self.skill.get("ball_handling", 0.7))
        strip = 1 - (1 - 0.1 * rate) ** (exposure / 0.1)
        return strip, (1 - strip) * (1 - escape), (1 - strip) * escape

    def protect(self, t):
        return expectation(self.run(self.here, "hold", t))

    def run(self, aim, move, duration=None):
        from .geometry import goal_section

        v = self.v
        b = v.body
        x, y = self.here
        dx, dy = aim[0] - x, aim[1] - y
        length = hypot(dx, dy)
        ux, uy = (dx / length, dy / length) if length else (0.0, 0.0)
        along = max(0.0, ux * b.vx + uy * b.vy)
        t = duration if duration is not None else self.interval
        travel = min(length, b.maximum_speed * t, along * t + 0.5 * b.acceleration * t * t)
        end = (x + travel * ux, y + travel * uy)
        # Race to the closest point on the segment. Retain has zero travel,
        # but opponents continue to close for the entire decision interval.
        hazard = 0.0
        nearest = None
        for p in self.opp:
            pt = rh.closest_on_run(p, self.here, end)
            eta = rb.typical_time_to(p, *pt, self.reaches.get(p.entity, b.reach), v)
            fraction = hypot(pt[0] - x, pt[1] - y) / travel if travel else 1.0
            available = t * fraction
            risk = chance(available - eta, self.uncertainty(p, available) / rb.TYPICAL_TOP)
            if risk > hazard or nearest is None:
                hazard = risk
                nearest = p, pt, eta
        if v.own_held and nearest:
            hazard = 1.0
        if nearest:
            threat, meet, eta = nearest
            strip, tackle, escape = self.contact_odds(threat, eta, move)
        else:
            meet, strip, tackle, escape = end, 0.0, 0.0, 1.0
        extending = move == "stretch"
        reach = 0.9 * b.reach if extending else 0.35 + 0.35 * b.reach
        goal = 100 - self.x(end) <= reach and goal_section(
            end[1], 0.62 * b.height, rb.SHOT_BALL_R_M, v.goal_radius
        )
        if goal:
            clean = self.finish
        elif boundary_risk(v, end):
            clean = self.lost(outside(end), True)
        else:
            clean = self.own(end, t)
        return dict(
            clear=(1 - hazard, clean),
            escape=(hazard * escape, self.own(meet, t)),
            tackle=(hazard * tackle, self.own(meet, t, True)),
            strip=(hazard * strip, self.loose(meet, t)),
        )

    def alternatives(self, option, called, tracks):
        i = option.intent
        if i.kind == "shoot":
            plan = search.shots(self.v, tracks, model=self)
            if plan:
                self.loose_probability = plan["loose_probability"]
                yield replace(i, aim=plan["aim"], height=plan["z"], speed=plan["speed"]), plan["branches"]
        elif i.kind == "pass" and i.aim:
            d = hypot(i.aim[0] - self.v.x, i.aim[1] - self.v.y)
            speeds = (
                (i.speed,) if option.label == "play:JET_EXCHANGE" else search.pass_speeds(self.v, i.target, d)
            )
            for speed in speeds:
                height = i.height if i.technique == "jet_toss" else 1.6
                if speed and search.feasible(self.v, d, speed, height):
                    launch = replace(i, speed=speed, height=height)
                    yield launch, self.transfer(launch, speed, called)
        elif i.kind == "handoff":
            yield i, self.transfer(i, 0.0, called)
        else:
            aim = i.aim if i.kind in ("carry", "stretch", "truck", "stiff_arm") and i.aim else self.here
            move = "stretch" if i.kind == "stretch" else i.contact or i.technique
            if aim == self.here and not i.contact:
                move = "hold"
            yield i, self.run(aim, move)


def price(view, tracks, options, record, preferred=None):
    """One PRISM draw per action. No inherited scores enter the expectation."""
    from . import cognition as c

    model = Values(view, tracks)
    winners = {}
    search_log = []
    for o in options:
        i = o.intent
        if i.kind in ("pass", "handoff") and (i.target, "red") in view.status_indicators:
            continue
        if (
            i.kind == "pass"
            and i.aim
            and (
                not c.in_own_zone(view.team, view.x, view.y, view) and c.in_own_zone(view.team, *i.aim, view)
            )
        ):
            continue
        key = (i.kind, i.target) if i.kind in ("handoff", "pass", "shoot") else i
        called = (
            preferred is not None
            and preferred.intent.target == i.target
            and preferred.intent.kind == i.kind
            or o.label.startswith("play:")
            or view.play_directive
            and view.play_directive[:2] == ("READ_EXCHANGE", i.target)
        )

        def offers(option):
            return [(i, br, model.loose_probability) for i, br in model.alternatives(option, called, tracks)]

        launches = offers(o)
        if not launches and i.kind == "pass" and i.target in model.mates:
            m = model.mates[i.target]
            if c.in_own_zone(view.team, view.x, view.y, view) or not c.in_own_zone(view.team, m.x, m.y, view):
                fallback = replace(o, intent=replace(i, aim=(m.x, m.y)))
                launches = offers(fallback)
        for intent, branches, recovery in launches:
            value = expectation(branches)
            if i.kind in ("pass", "shoot"):
                search_log.append((i.target, intent.aim, intent.speed, value))
            if key not in winners or winners[key][0].value < value:
                winners[key] = replace(o, intent=intent, value=value), branches, recovery
    if not winners:
        from .prism_core import proposed, Option

        retain = proposed(options[0].intent, "retain")
        branches = model.run(model.here, "hold")
        winners[retain] = (
            Option(retain, expectation(branches), "playmaking", "protect"),
            branches,
            model.loose_probability,
        )
    record["flight_search"] = search_log
    record["ep_options"] = [(o.label, o.value, branches) for o, branches, _ in winners.values()]
    record["ep_recovery"] = {(o.label): p for o, _, p in winners.values()}
    return [o for o, _, _ in winners.values()]
