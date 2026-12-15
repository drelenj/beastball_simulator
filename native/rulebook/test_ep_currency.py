"""RB-3.51. Test final values, not a provisional tactical ranking."""

from dataclasses import replace
import pytest
from native import ep_currency as ep
from . import test_open_menu as old
from .test_rb348_read_handoff import carrier_menu
from audit.native.soak.run import CONFIGS


def scene(sign, d=10.0):
    v, b = old.setup(sign, d)
    bands = ((10, 2), (20, 3), (None, 4))
    return replace(
        v, paired_fixes=(*v.paired_fixes, "ep_currency"), ladder_data=(0, 7, bands, *v.ladder_data[3:])
    ), b


def test_currency_is_opt_in():
    assert CONFIGS["FINAL4_K10_PC9"] == (*CONFIGS["FINAL4_K10_PC8"], "ep_currency")
    assert CONFIGS["FINAL4_K10_PC7R"] == (*CONFIGS["FINAL4_K10_PC7"], "read_staging_stride")
    assert CONFIGS["FINAL4_K10_ATLAS_EB8"] == (*CONFIGS["FINAL4_K10_ATLAS_EB7"], "ep_currency")


@pytest.mark.parametrize("kind", ("live", "scrim", "toss", "snap40"))
@pytest.mark.parametrize("count", (0, 1, 2))
def test_table(kind, count):
    assert len(ep.knowledge()) == 4 * 3 * 3 * 20 * 2
    for x in (0, 5, 25, 40, 95, 100):
        for y in (35, 20, 0):
            assert ep.lookup(x, y, count, 10000, kind) == ep.lookup(x, 100 - y, count, 10000, kind)
    assert ep.lookup(22.5, 27.5, count, 5000, kind) == ep.knowledge()[kind, count, 0, 1, 4]
    assert ep.lookup(22.5, 27.5, count, 20000, kind) == ep.knowledge()[kind, count, 1, 1, 4]
    assert ep.lookup(85, 35, 3, 20000) == -ep.lookup(40, 35, 0, 30000, "scrim")
    assert ep.lookup(10, 25, count, 0) == -ep.lookup(90, 25, 0, 30000, "scrim")


@pytest.mark.parametrize("sign", (-1, 1))
def test_ep_transfer_preference_and_loss(sign):
    v, b = scene(sign)
    opts, r = carrier_menu(v, b)
    other = replace(b.tracks[0], x=v.x + 25 * sign)
    defender = replace(other, entity="B1", team="B", x=v.x + 12 * sign)
    bad = replace(b, tracks=(other, defender))
    risky, rb = carrier_menu(v, bad)
    prob = next(p["interception"][0] for name, _, p in rb["ep_options"] if name == "pass:A1")
    assert prob > 0.9
    assert opts["pass:A1"] > risky["pass:A1"]
    model = ep.Values(v, b.tracks)
    out = model.lost(ep.outside((v.x + 10 * sign, 50), model.here), True)
    assert ep.expectation({"out": (1.0, out)}) < opts["retain:"]
    assert model.own((v.x + 10 * sign, 50), 0) == ep.lookup(30, 50, 0, 30000)


@pytest.mark.parametrize("sign", (-1, 1))
def test_outcomes(sign):
    v, b = scene(sign, 1.0)
    p = replace(b.tracks[0], entity="B1", team="B", x=v.x + sign * 0.5)
    b = replace(b, tracks=(*b.tracks, p))
    _, r = carrier_menu(v, b)
    seen = set()
    for label, value, branches in r["ep_options"]:
        assert all(0 <= p <= 1 for p, _ in branches.values())
        assert ep.expectation(branches) == pytest.approx(value)
        seen.update(branches)
    assert {
        "interception",
        "miss",
        "strip",
        "tackle",
        "escape",
        "complete",
        "rejected",
        "goal",
        "block",
        "drop",
    } <= seen
    m = ep.Values(v, b.tracks)
    assert m.secured("A1", 30, 0) > m.secured("A1", 100, 0)
    assert m.run((v.x, v.y), "brace")["tackle"][0] > 0
    assert m.loose((v.x, v.y), 0) <= m.own((v.x, v.y), 0)


@pytest.mark.parametrize("sign", (-1, 1))
@pytest.mark.parametrize("d", (3, 4, 20, 22, 30, 32, 34))
def test_distance_and_clock_edges(sign, d):
    values = []
    for distance in (d - 0.01, d, d + 0.01):
        v, b = scene(sign, distance)
        opts = carrier_menu(v, b)[0]
        assert opts == carrier_menu(replace(v, own_control_ms=600), b)[0]
        pos = 100 - v.own_goal_x - sign * distance
        w = replace(v, x=pos, body=replace(v.body, x=pos))
        # Hold official scoring fixed across the 3 and 20 m scoring planes
        # to isolate tactical discontinuities from the mandatory point steps.
        w = replace(w, ladder_data=(0, 7, ((None, 4),), 0, *w.ladder_data[4:]))
        shots = carrier_menu(w, b)[0]
        values.append((opts["pass:A1"], shots["shoot:"]))
    for scores in zip(*values):
        assert max(scores) - min(scores) < 0.1


@pytest.mark.parametrize("sign", (-1, 1))
def test_retry_stride_and_edge_cost(sign, monkeypatch):
    v, b = scene(sign, 1.0)
    values = []
    for share in (0.24, 0.25):
        track = replace(b.tracks[0], vx=sign * 30 * share)
        opts = carrier_menu(v, replace(b, tracks=(track,)))[0]
        values.append(opts["read_give:A1"])
    assert abs(values[0] - values[1]) < 0.1
    with monkeypatch.context() as ctx:
        ctx.setattr(old, "setup", scene_with_real_bands)
        old.test_pressure_feedback_exchange(sign, ctx)


def test_hidden_swap(monkeypatch):
    monkeypatch.setitem(CONFIGS, "FINAL4_K10_PC8", CONFIGS["FINAL4_K10_PC9"])
    old.test_same_evidence_hidden_world(monkeypatch)


@pytest.mark.parametrize("sign", (-1, 1))
def test_wide_card_menu(sign, monkeypatch):
    monkeypatch.setattr(old, "setup", scene_with_real_bands)
    for name in old.CARDS:
        for mode in ("frozen", "expired", "failed_mesh"):
            old.test_ordinary_survives(sign, name, mode)


setup_original = old.setup


def scene_with_real_bands(sign, d=12.0):
    v, b = setup_original(sign, d)
    return replace(
        v,
        paired_fixes=(*v.paired_fixes, "ep_currency"),
        ladder_data=(0, 7, ((10, 2), (20, 3), (None, 4)), *v.ladder_data[3:]),
    ), b


def test_real_awards_change_only_where_required():
    v, _ = scene(1)
    assert [ep.ladder.release_points(v, d) for d in (2.99, 3, 9.99, 10, 19.99, 20)] == [7, 2, 2, 3, 3, 4]


def test_coordination_and_strip_hazard():
    v, b = scene(1)
    m = ep.Values(v, b.tracks)
    runner = replace(b.tracks[0], vx=10.0)
    defender = replace(runner, entity="B1", team="B")
    assert m.uncertainty(runner, 0.5, True) < m.uncertainty(runner, 0.5, False)
    brace = m.contact_odds(defender, 0.2, "brace")
    normal = m.contact_odds(defender, 0.2, "hold")
    assert 0 < brace[0] < normal[0]
    assert sum(normal) == pytest.approx(1)
