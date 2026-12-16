"""Physical gaze, delayed attention, visual masks and throw pitch."""

from dataclasses import replace
from math import cos, hypot, pi, radians, sin, sqrt
from random import Random

import pytest

from audit.native.atlas52 import lab
from audit.native.soak import run
from native import cognition as C, gaze, individuation as ind, roster
from native.rulebook.scoring_audit import new_flight


def setup(sign, role="field", blocked=False, speed=0.0):
    p = lab.build(1, switches=(*run.CONTACT_SWITCHES, "gaze")).create(record=False).port
    s = p.m.s
    k = next(a for a in s.players.values() if a.active and a.role == role)
    k.x = k.y = 50.0
    k.facing = (sign, 0.0)
    k.vx = sign * speed * k.a.maximum_speed
    k.vy = 0.0
    q = next(
        a
        for a in s.players.values()
        if a.active and a.team != k.team and a.role == "field"
    )
    s.players = {k.id: k}
    if blocked:
        q.x, q.y = 50.0 - 10 * sign, 50.0
        s.players[q.id] = q
    s.now = 60000
    s.phase = p.types.Phase.LIVE
    s.restart = None
    new_flight(p, (50.0 - 20 * sign, 50.0, 1.5), (20.0 * sign, 0.0, 0.0))
    s.ball.mode = p.types.BallMode.PASS
    s.ball.intended = k.id
    return p, k


def sight(p, k):
    p.capture(p.m.s.now, [k.id])
    return p.frames[k.id][-1].ball_course


def look_back(p, k, xy):
    i = C.ActionIntent(
        "g", "v", k.id, "receive", None, (100.0, 50.0), None, xy, p.m.s.now
    )
    gaze.request(p, i)


def advance(p, span):
    now = p.m.s.now
    p.m.s.now += span
    gaze.advance(p, now)


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize("role", ["field", "keeper"])
def test_stopped_sees_behind_after_reaction_and_turn(sign, role):
    p, k = setup(sign, role)
    assert not sight(p, k)
    look_back(p, k, (50.0 - 20 * sign, 50.0))
    advance(p, p.decision_interval_ms(k.id))
    assert k.facing == pytest.approx((sign, 0.0)) and not sight(p, k)
    advance(p, 500)
    assert sight(p, k)
    assert k.facing[0] * sign == pytest.approx(cos(pi * k.a.agility))
    advance(p, 500)
    assert k.facing[0] * sign == pytest.approx(-1.0)


@pytest.mark.parametrize("sign", [1, -1])
def test_route_runner_sees_incoming_pass_without_turning_body(sign):
    p, k = setup(sign, speed=1.0)
    assert not sight(p, k)
    # The passer is 105 degrees off the running line.
    theta = radians(105)
    look_back(p, k, (50 + sign * 20 * cos(theta), 50 + 20 * sin(theta)))
    advance(p, p.decision_interval_ms(k.id) + 300)
    assert sight(p, k)
    assert k.facing == (sign, 0.0)
    look_back(p, k, (50.0 - 20 * sign, 50.0))
    advance(p, p.decision_interval_ms(k.id) + 500)
    assert abs(
        gaze.wrap(p.gaze[k.id].angle - (0 if sign == 1 else pi))
    ) == pytest.approx(radians(110))


@pytest.mark.parametrize("sign", [1, -1])
def test_occlusion_survives_turn(sign):
    p, k = setup(sign, blocked=True)
    look_back(p, k, (50.0 - 20 * sign, 50.0))
    advance(p, 1000)
    assert not sight(p, k)
    p.m.s.players = {k.id: k}
    assert sight(p, k)


def test_signed_evidence_only():
    p, k = setup(1)
    k.facing = (-1.0, 0.0)
    assert sight(p, k)
    view, b = p.view(k.id, p.m.s.now + p.config.latency_ms)
    intent = C.ActionIntent(
        "g", "v", k.id, "receive", None, (95.0, 10.0), None, None, view.delivered_ms
    )
    result = gaze.attend(view, b, intent)
    assert result.gaze == pytest.approx((b.ball_course.x, b.ball_course.y))
    p.m.s.ball.x = 90.0
    k.a.awareness = 0.4
    assert gaze.attend(view, b, intent) == result
    mark = C.Track("opp", "B", "field", 60.0, 10.0, 0.0, 0.0, view.delivered_ms)
    assert gaze.attend(
        view, replace(b, tracks=(mark,)), replace(intent, kind="mark", target="opp")
    ).gaze == (60.0, 10.0)


def test_reaction_queue_and_slow_limit():
    p, k = setup(1)
    k.native_individual["reaction"] = 1.0
    look_back(p, k, (50.0, 70.0))
    delay = p.decision_interval_ms(k.id)
    assert delay == round(p.config.decision_ms * 0.88)
    advance(p, delay - 100)
    look_back(p, k, (50.0, 20.0))
    advance(p, 200)
    assert p.gaze[k.id].angle == pytest.approx(gaze.TURN_RATE * 0.1)
    assert gaze.limit(0.1, 30) == pi
    assert gaze.limit(15, 30) > gaze.limit(30, 30)


@pytest.mark.parametrize("power", [0.4, 0.7, 1.0])
def test_independent_pitch_matches_frozen_lab(power):
    v = (roster.max_throw_speed(power) * 0.8, 0.0, 5.0)
    seed = 537
    rng = Random(seed)
    width = sqrt(3) * roster.throw_error_base_deg(0.7) * hypot(*v) / 67
    a = ind.delivery_velocity(v, 0.7, rng.uniform(-1, 1))
    a = ind.yaw_velocity(a, rng.uniform(-width, width))
    b = ind.pitch_velocity(a, rng.uniform(-width, width))
    assert b == pytest.approx(lab.delivery(v, 0.7, 0.7, seed, True))
    assert hypot(*b) == pytest.approx(hypot(*v))


def test_switch_isolation():
    assert run.CONFIGS["FINAL5_K10_PC7R_GZ"] == (
        *run.CONFIGS["FINAL5_K10_PC7R"],
        "gaze",
    )
    assert run.CONFIGS["FINAL5_K10_PC7R_GZP"] == (
        *run.CONFIGS["FINAL5_K10_PC7R_GZ"],
        "pitch_error",
    )
    for name, flags in run.CONFIGS.items():
        if not name.endswith(("_GZ", "_GZP")):
            assert not {"gaze", "pitch_error"}.intersection(flags)
