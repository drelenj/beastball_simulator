"""Pytest suite for RB-3.44 sustained_block, lane_plays, lane_reading, and quick_game."""
from types import SimpleNamespace as NS
import pytest

from native.cognition import ActionIntent, BeliefState, Track
from native.play_options import directive_option, lane_reading_option, quick_pass_option
from native.prism_core import Menu, Option, proposed
from native.rulebook.handoff_block import (
    HandoffBlock,
    defender_shed_speed_mps,
    mirror_speed_mps,
    push_force_n,
)
from native.rulebook.plays import (
    Play,
    assign_lane_jobs,
    assign_quick_routes,
    lane_center_y,
    setup_positions,
)
from native.roster import rb3_control_rosters
from native.run import run_match
from .config import RulebookConfigV3
from .port import RulebookPort


def _make_block_fixture(sustained=True, b_strength=.70, b_blocking=.70, b_mass=230.,
                        b_agility=.70, d_strength=.70, d_blocking=.70, d_mass=230.,
                        d_agility=.70):
    rosters = rb3_control_rosters()
    switches = ('sustained_block',) if sustained else ()
    cfg = RulebookConfigV3(
        roster_digests=tuple(rosters[t].digest for t in ('A', 'B')),
        rb3_handoff_block_enabled=True,
        rb333=switches,
    )
    p = RulebookPort(1, cfg, rosters=rosters)
    s, m, e = p.m.s, p.m, p.m.e
    s.now, s.live_ms, s.phase, s.restart, s.owner = 60000, 60000, p.types.Phase.LIVE, None, 'A'
    e.hunt_cleared = True
    e.possession.pp = e.possession.tc = 'A'

    carrier, blocker, defender = s.players['A:0'], s.players['A:1'], s.players['B:0']
    for q in s.players.values():
        if q.role != 'archer':
            q.x, q.y, q.vx, q.vy = 10., 10., 0., 0.
            q.target = (q.x, q.y)

    carrier.x, carrier.y = 44., 50.
    blocker.x, blocker.y = 50., 50.
    gap = blocker.radius + defender.radius + .05
    defender.x, defender.y = blocker.x + gap, 50.
    blocker.facing, defender.facing = (1., 0.), (-1., 0.)

    blocker.a.strength, blocker.a.blocking, blocker.a.mass = b_strength, b_blocking, b_mass
    blocker.a.agility, blocker.a.turning = b_agility, 16.25 * b_agility
    defender.a.strength, defender.a.blocking, defender.a.mass = d_strength, d_blocking, d_mass
    defender.a.agility, defender.a.turning = d_agility, 16.25 * d_agility

    s.ball = p.types.Ball(mode=p.types.BallMode.CONTROLLED, carrier=carrier.id,
                          control_time=s.now, last_touch='A', scoring=True)
    e.follow_carrier()
    intent = ActionIntent('i-blk', 'd-blk', blocker.id, 'block', defender.id,
                          (carrier.x, carrier.y), None, None, s.now)
    blocker.native_intent = intent
    res = p.rb317.submit(blocker, intent)
    assert res['status'] == 'accepted'
    return p, carrier, blocker, defender


def _step_contest(p, blocker, defender, target_xy, steps=8, dt_ms=100):
    s, m = p.m.s, p.m
    defender.target = target_xy
    for _ in range(steps):
        p.rb317.update_blocks(steer=True)
        # Apply sustained block directly over dt_ms (defender driving toward target_xy)
        defender.vx = max(-8., min(8., (target_xy[0] - defender.x) * 2.))
        defender.vy = max(-8., min(8., (target_xy[1] - defender.y) * 2.))
        p.rb317._drive_sustained(defender, dt_ms / 1000., True, s.players['A:0'])
        defender.x += defender.vx * (dt_ms / 1000.)
        defender.y += defender.vy * (dt_ms / 1000.)
        # Blocker stays on protected side of defender if not shed
        if (blocker.id, defender.id) in p.rb317.engaged:
            blocker.x = min(defender.x - (blocker.radius + defender.radius), blocker.x)
        s.now += dt_ms
        s.live_ms += dt_ms
        p.rb317.update_blocks(steer=False)


def test_sustained_block_stalemate_holds_for_equal_players():
    p, carrier, blocker, defender = _make_block_fixture(sustained=True)
    start_x = defender.x
    _step_contest(p, blocker, defender, (carrier.x, carrier.y), steps=6, dt_ms=100)
    assert (blocker.id, defender.id) in p.rb317.engaged
    duration = p.m.s.live_ms - p.rb317.engaged[(blocker.id, defender.id)]
    assert duration >= 500
    # Equal players stalemate: defender does not blow through to carrier.
    assert defender.x >= start_x - 1.5


def test_sustained_block_stronger_blocker_drives_weaker_defender_back():
    p, carrier, blocker, defender = _make_block_fixture(
        sustained=True, b_strength=.95, b_blocking=.95, b_mass=270.,
        d_strength=.45, d_blocking=.45, d_mass=195.
    )
    assert push_force_n(blocker) > push_force_n(defender) * 1.5
    start_x = defender.x
    _step_contest(p, blocker, defender, (carrier.x, carrier.y), steps=8, dt_ms=100)
    # Blocker at x=50 protects carrier at x=44 -> drives defender in +x direction.
    assert defender.x > start_x + .5
    assert any(ev['event'] == 'block_drive_back' for ev in p.m.e.log)


def test_sustained_block_agile_defender_sheds_laterally():
    p, carrier, blocker, defender = _make_block_fixture(
        sustained=True, b_agility=.45, b_blocking=.55,
        d_agility=.98, d_strength=.70
    )
    assert defender_shed_speed_mps(defender) > mirror_speed_mps(blocker)
    # Defender works laterally around blocker's shoulder toward (48, 56).
    _step_contest(p, blocker, defender, (48., 56.), steps=10, dt_ms=100)
    shed_events = [ev for ev in p.m.e.log if ev['event'] == 'block_shed']
    assert any(ev['data'].get('outcome') == 'shed' for ev in shed_events)


def test_sustained_block_never_grips_or_pulls_retreating_defender():
    p, carrier, blocker, defender = _make_block_fixture(sustained=True)
    # Defender actively retreats away from protected point (+x): must never be pulled back.
    defender.target = (70., 50.)
    defender.vx, defender.vy = 4., 0.
    p.rb317.update_blocks(steer=True)
    vx_before = defender.vx
    p.rb317._drive_sustained(defender, .1, True, carrier)
    assert defender.vx == pytest.approx(vx_before)
    # No c3_holds (no off-ball gripping) and zero illegal contact fouls.
    assert not p.m.c3_holds
    assert not any(ev['event'] == 'foul' for ev in p.m.e.log)


def test_lane_play_assigns_seal_lead_and_double_one_to_one():
    attackers = [f'A:{i}' for i in range(11)]
    snapper, receiver = 'A:0', 'A:1'
    spots, _ = setup_positions(attackers, snapper, receiver, 50., 1., 'N')
    ly = lane_center_y('LANE_IS', 'N')
    assert ly == pytest.approx(54.)
    assert lane_center_y('LANE_IS', 'M') == pytest.approx(46.)
    jobs = assign_lane_jobs(attackers, snapper, receiver, spots, 50., 1., ly)
    assert set(jobs) == set(attackers) - {snapper, receiver}
    kinds = [j[0] for j in jobs.values()]
    assert kinds.count('LANE_LEAD') == 2
    assert kinds.count('LANE_DOUBLE') == 2
    assert 'LANE_SEAL_IN' in kinds and 'LANE_SEAL_OUT' in kinds

    # Verify Play.directive routes LANE_CARRY to carrier and lane jobs to blockers
    play = Play('r1', 'A', 'LANE_IS', 'FREE', {}, {}, {}, {},
                receiver=receiver, start_ms=60000,
                lane_call=(50., ly, 1., 4.), lane_jobs=jobs)
    assert play.directive(receiver, carrier=receiver)[0] == 'LANE_CARRY'
    blocker_id = next(iter(jobs))
    assert play.directive(blocker_id, carrier=receiver)[0] == jobs[blocker_id][0]


def test_lane_seal_directive_protects_lane_edge_not_carrier():
    base = ActionIntent('i', 'd', 'A:2', 'support', None, None, None, None, 100)
    view = NS(
        athlete='A:2', team='A', role='field', x=49., y=51., own_goal_x=0., attack_sign=1,
        delivered_ms=100, status_indicators=(), paired_fixes=('lane_plays',),
        play_directive=('LANE_SEAL_IN', None, (50., 54., 1., 1.)), zone_radius=20.
    )
    threat = Track('B:2', 'B', 'field', 53., 51.5, -2., 1., 100)
    opt, _ = directive_option(view, None, [threat], base, {'believed_carrier': ('A:1', 'A')})
    assert opt is not None and opt.intent.kind == 'block'
    assert opt.intent.target == 'B:2'
    # Protected point lies on the lane centreline (y=54), walling B:2 inside/away from lane.
    assert opt.intent.aim[1] == pytest.approx(54.)


def test_lane_reading_carrier_picks_open_gap_at_rating_one():
    base = ActionIntent('i', 'd', 'A:1', 'carry', None, None, None, None, 100)
    view = NS(
        athlete='A:1', team='A', role='field', holds_ball=True, x=45., y=50.,
        own_goal_x=0., attack_sign=1, delivered_ms=100, own_skills=(),
        body=NS(vx=4., vy=0., z=0., height=2.4, reach=1.25, maximum_speed=31., acceleration=9., braking=12.),
        body_reach=(), registry_ratings=(('playmaking', 1.0),), core_entropy='seed/A:1/100',
        paired_fixes=('lane_reading',), cognition='native-rb/3', rb319='',
        play_directive=('LANE_CARRY', None, (50., 58., 1., 4.)),
    )
    # Stack defenders straight ahead (y=50) and weak side (y=42..46); y=58 is wide open.
    opps = [
        Track('B:1', 'B', 'field', 50., 50., -3., 0., 100),
        Track('B:2', 'B', 'field', 51., 46., -3., 0., 100),
        Track('B:3', 'B', 'field', 51., 42., -3., 0., 100),
    ]
    belief = BeliefState('b', 'o', tuple(opps), (), 2000, None, None, ())
    lane_opt = lane_reading_option(view, belief, opps, base)
    assert lane_opt is not None
    assert lane_opt.intent.aim[1] >= 56.
    # At playmaking=1.0, Menu deterministically picks the open lane over congested straight carry.
    congested = Option(proposed(base, 'carry', aim=(57., 50.)), 2.0, 'playmaking', 'carry:')
    menu = Menu(view)
    picked = menu.choose('carrier', [congested, lane_opt])
    assert picked.intent.aim == lane_opt.intent.aim


def test_quick_game_routes_and_early_pass_window():
    attackers = [f'A:{i}' for i in range(11)]
    spots, _ = setup_positions(attackers, 'A:0', 'A:1', 50., 1., 'N')
    routes = assign_quick_routes(attackers, 'A:0', 'A:1', spots, 50., 1., 100.)
    assert len(routes) == 4
    for pid, (tx, ty) in routes.items():
        assert 53. <= tx <= 58.5
        assert abs(ty - 50.) > abs(spots[pid][1] - 50.)

    base = ActionIntent('i', 'd', 'A:1', 'carry', None, None, None, None, 100)
    target_id = sorted(routes)[0]
    view = NS(
        athlete='A:1', team='A', role='field', holds_ball=True, x=45., y=50.,
        own_goal_x=0., attack_sign=1, delivered_ms=100, own_control_ms=600,
        body=NS(vx=0., vy=0., z=0., height=2.4, reach=1.25, maximum_speed=31., acceleration=9., braking=12.),
        body_reach=(), status_indicators=(), paired_fixes=('quick_game',),
        cognition='native-rb/3', rb319='', max_throw_speed=80., registry_ratings=(),
        play_directive=('QUICK_READ', None, tuple(sorted(routes))),
    )
    mate = Track(target_id, 'A', 'field', 54., 66., 4., 2., 100)
    opp = Track('B:1', 'B', 'field', 52., 50., -3., 0., 100)
    belief = BeliefState('b', 'o', (mate, opp), (), 2000, None, None, ())
    opt = quick_pass_option(view, belief, [mate, opp], base)
    assert opt is not None and opt.intent.kind == 'pass' and opt.intent.target == target_id
    # After the 1.5 s quick window expires, option is no longer surfaced.
    view.own_control_ms = 1800
    assert quick_pass_option(view, belief, [mate, opp], base) is None


def test_identical_hashes_with_all_switches_off():
    rosters = rb3_control_rosters()
    cfg = RulebookConfigV3(roster_digests=tuple(rosters[t].digest for t in ('A', 'B')))
    r1 = run_match(seed=1, config=cfg, rosters=rosters, max_seconds=15)
    r2 = run_match(seed=1, config=cfg, rosters=rosters, max_seconds=15)
    assert r1['trace_hash'] == r2['trace_hash']
    assert r1['state_hash'] == r2['state_hash']
