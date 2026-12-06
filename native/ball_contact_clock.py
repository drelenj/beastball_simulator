"""Native same-millisecond ball contact rule and event queue diagnostic."""
from dataclasses import asdict
from math import dist
import json


def already_contacted(ball, player, at):
    stamp = getattr(ball, '_native_contact_clock', None)
    return stamp is not None and stamp[0] == at and player in stamp[1]


def mark_contacts(ball, at, players):
    # A deflection changes the course version but leaves the same physical
    # ball. Keep the witness on that ball, separate from its trajectory.
    stamp = getattr(ball, '_native_contact_clock', None)
    previous = stamp[1] if stamp is not None and stamp[0] == at else ()
    ball._native_contact_clock = (at, frozenset(previous).union(players))


def body_candidates(match, candidates, ms):
    s = match.s
    return [entry for entry in candidates
            if not already_contacted(s.ball, entry[2], s.now+int(entry[0]*ms))]


def event_storm(state, at, recent):
    ball = state.ball
    origin = (ball.x,ball.y,ball.z)
    players = sorted((p for p in state.players.values() if p.active),
                     key=lambda p:(dist(origin,(p.x,p.y,p.z)),p.id))[:5]
    error = RuntimeError('event storm')
    error.add_note(json.dumps(dict(
        timestamp_ms=at, last_events=[asdict(event) for event in recent], ball=asdict(ball),
        nearest_players=[dict(id=p.id,role=p.role,position=(p.x,p.y,p.z),
                              velocity=(p.vx,p.vy,p.vz)) for p in players],
    ), default=str, sort_keys=True))
    raise error
