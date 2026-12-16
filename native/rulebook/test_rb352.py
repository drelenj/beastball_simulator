"""Contract boundaries for the offline lab, observations and historical presets."""

from math import hypot
import pytest
from audit.native.soak import run
from audit.native.atlas52 import lab, outcomes as o


def event(k, t, **d):
    return dict(event=k, t_ms=t, data=d)


def release(kind):
    return event("release", 0, kind=kind, player="A:1", target="A:2")


def test_final5_promotes_only_read_staging():
    for name, flags in run.CONFIGS.items():
        assert not set(lab.ARMS[1:]).intersection(flags)
        if name.startswith("FINAL4"):
            assert run.CONFIGS[name.replace("FINAL4", "FINAL5")] == (
                flags
                if "read_staging_stride" in flags
                else (*flags, "read_staging_stride")
            )
    assert run.FINAL5 == (*run.FINAL4, "read_staging_stride")
    assert run.CONFIGS["FINAL5_K10_PC7R"] == run.CONFIGS["FINAL4_K10_PC7R"]


def test_lab_delivery_conserves_speed_and_yaw():
    v = (-54.0, 3.0, 6.0)
    a, b = [lab.delivery(v, 0.7, 0.7, 15, flag) for flag in (False, True)]
    assert a[2] != b[2] and a[1] / a[0] == pytest.approx(b[1] / b[0])
    assert hypot(*a) == pytest.approx(hypot(*v)) == hypot(*b)


def test_lab_physics_and_isolation():
    l = lab.Lab()
    assert l.k.a.height == 3.048
    assert len(lab.GRID) == 2160
    origin = (70, 50, l.z)
    low = lab.bm.launch_for(origin, (0.0, 50.0, 1.5), 55.0, l.P)[0]
    lob = lab.high_arc(origin, 55.0, l.P)[0]
    assert lob[2] > low[2]
    for v in (low, lob):
        assert lab.plane((*origin, *v), l.P, l.radius, whole=False) == pytest.approx(
            (50, 1.5), abs=0.001
        )
    a = l.cell(1130, 3)
    l.cell(944, 1)
    assert a == l.cell(1130, 3)
    assert a["baseline"]["target"] == a["course"]["target"]


@pytest.mark.parametrize(
    "player,ground,expected",
    [
        ("A:2", [], "target"),
        ("A:3", [], "other_teammate"),
        ("B:3", [], "intercepted"),
        ("B:3", [5], "loose_opponent"),
        ("A:2", [5], "loose_own"),
    ],
)
def test_pass_resolution(player, ground, expected):
    assert o.flight(
        [release("pass"), event("control", 10, player=player)], 0, set(), ground
    ) == (expected, 1)


def test_deflection_and_stoppage():
    start = [release("pass"), event("touch", 10, player="B:2")]
    for e, label in [
        (event("boundary", 12), "out"),
        (event("control", 11, player="A:2"), "loose_own"),
        (event("period_end", 12), "dead"),
    ]:
        assert o.flight(start + [e], 0, set(), [])[0] == label


def test_keeper_parry_can_score_and_control_can_precede_contact():
    r = release("shot")
    p = event("keeper_contact", 15, player="B:K")
    k = {"B:K"}
    for seq, label in [
        ([p, event("goal", 30, team="A", method="release")], "goal"),
        ([p, event("boundary", 31)], "saved_loose"),
        ([event("control", 15, player="B:K"), p], "saved_secured"),
        ([event("control", 13, player="B:3")], "blocked"),
        ([event("boundary", 32)], "wide_high"),
    ]:
        assert o.flight([r] + seq, 0, k, [])[0] == label


def test_full_spell_stops_on_first_terminal_action():
    tackle = event("tackle_count", 2000, target="A:1")
    assert o.spell([event("c3_hold_start", 100), tackle], 0, "A:1") == ("tackle", 1)
    assert o.spell([release("pass"), tackle], 0, "A:1") == ("free", 0)
    assert o.spell([event("boundary", 100), tackle], 0, "A:1") == ("out", 0)
    assert o.spell([release("loose"), tackle], 0, "A:1") == ("strip", 0)


def test_pc9_probability_mass_and_conditional_recovery():
    c = dict(
        action="pass",
        branches={
            k: (v, 1)
            for k, v in dict(
                target=0.1,
                immediate_tackle=0.1,
                drop=0.2,
                loose=0.2,
                out=0.1,
                interception=0.3,
            ).items()
        },
        recovery=0.25,
    )
    assert o.forecast(c) == pytest.approx(
        dict(
            target=0.2,
            other_teammate=0,
            dead=0,
            out=0.1,
            loose_own=0.1,
            loose_opponent=0.3,
            intercepted=0.3,
        )
    )


def test_gate_equality_and_bin_size():
    def gate(n):
        return next(
            o.summarize([("pass", "out", 0.11, 0)] * n + [("pass", "out", 0, 0)] * 150)
        )[-2]

    assert gate(49) and not gate(50)
    assert next(o.summarize([("pass", "out", 0.03, 0)] * 50))[-2]


def test_rebound_whistle_does_not_stop_the_next_trial():
    sim = lab.Lab()
    origin = (30.0, 50.0, sim.z)
    launch = lab.high_arc(origin, 67.05, sim.P)[0]
    seed = 52059152
    v = lab.delivery(launch, 0.4, sim.touch, seed, True)
    assert sim.trial(origin, v, seed, "line", False) == ("ZR-1", False)
    assert sim.cell(987, 2) == lab.Lab().cell(987, 2)


def test_same_tick_control_only_ends_free_on_a_confirmed_transfer():
    exchange = [
        event("control", 20, player="A:1"),
        event("control", 70, player="A:2"),
        event("handoff_complete", 70, giver="A:1", receiver="A:2"),
        event("boundary", 140),
    ]
    assert o.spell(exchange, 0, "A:1") == ("free", 1)
    exchange[2]["t_ms"] += 1
    assert o.spell(exchange, 0, "A:1") == ("other", 1)
