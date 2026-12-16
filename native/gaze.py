"""Voluntary attention, with a delayed neck/torso motor shared by all ground athletes.

110 degrees and 0.3 m/s are RB-3.53 specifications. One revolution/s is
a lab assumption for rapid voluntary head turns, not a measured rating.
The planted body's ceiling uses the same rate scaled by effective Agility.
"""

from dataclasses import dataclass, field, replace
from math import atan2, cos, sin, pi, radians, tau

RUN_LIMIT = radians(110)
TURN_RATE = tau
STILL = 0.3


def attend(view, belief, intent):
    """Choose an attended point without consulting the world or another athlete."""
    tracks = {t.entity: t for t in belief.tracks}
    holder = view.signals.direct_holder
    mark = intent.target if intent.kind == "mark" else None
    point = None
    if view.holds_ball:
        point = intent.aim
        if point is None and intent.target in tracks:
            t = tracks[intent.target]
            point = t.x, t.y
    else:
        course = belief.ball_course
        if mark in tracks:
            t = tracks[mark]
            point = t.x, t.y
        elif course is not None:
            point = course.x, course.y
        elif (t := tracks.get("BALL") or tracks.get(holder)) is not None:
            point = t.x, t.y
        elif belief.last_ball:
            point = belief.last_ball[:2]
        elif view.signals.pass_call and view.signals.pass_call[1] == view.athlete:
            point = view.signals.pass_call[2:4]
    # A fixed public reference when neither the ball nor a task is known.
    # No automatic sweep, no access to an unseen ball.
    if point is None:
        point = intent.gaze or view.signals.restart_xy or intent.aim
    if point is None or point == (view.x, view.y):
        point = (50.0, 50.0)
    return replace(intent, gaze=tuple(point[:2]))


def wrap(delta):
    return (delta + pi) % tau - pi


def clamp(x, limit):
    return min(limit, max(-limit, x))


def limit(speed, top):
    return pi - (pi - RUN_LIMIT) * min(1.0, max(0.0, speed - STILL) / (top - STILL))


@dataclass
class Look:
    angle: float
    target: tuple | None = None
    pending: list = field(default_factory=list)

    def turn(self, actor, dt):
        body = atan2(actor.facing[1], actor.facing[0])
        angle = self.angle
        if self.target is not None:
            dx, dy = self.target[0] - actor.x, self.target[1] - actor.y
            if dx or dy:
                goal = atan2(dy, dx)
                if actor.speed < STILL:
                    body += clamp(wrap(goal - body), TURN_RATE * actor.a.agility * dt)
                    actor.facing = (cos(body), sin(body))
                angle += clamp(wrap(goal - angle), TURN_RATE * dt)
        # A turn of the whole body can mechanically sweep the gaze into
        # its permitted arc, independently of voluntary head motion.
        self.angle = body + clamp(
            wrap(angle - body), limit(actor.speed, actor.a.maximum_speed)
        )

    def advance(self, actor, start, end):
        while self.pending and self.pending[0][0] <= end:
            due, target = self.pending.pop(0)
            if due > start:
                self.turn(actor, (due - start) / 1000)
                start = due
            self.target = target
        self.turn(actor, (end - start) / 1000)


def request(port, intent):
    actor = port.m.s.players[intent.athlete]
    if actor.role == "archer" or not actor.active or intent.gaze is None:
        return
    look = port.gaze.get(actor.id)
    if look is None:
        look = port.gaze[actor.id] = Look(atan2(actor.facing[1], actor.facing[0]))
    # Keep earlier motor requests even if another decision arrives first.
    look.pending.append(
        (intent.decided_ms + port.decision_interval_ms(actor.id), intent.gaze)
    )


def advance(port, start):
    s = port.m.s
    for pid, look in tuple(port.gaze.items()):
        actor = s.players[pid]
        if not actor.active:
            del port.gaze[pid]
        elif actor.eligible(start):
            look.advance(actor, start, s.now)
