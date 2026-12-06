"""Pytest suite for RB-3.44 blocking/lanes/quick_game (Part A) and RB-3.45 contact_layer (Part B)."""
from types import SimpleNamespace as NS
import pytest

from native.cognition import ActionIntent, BeliefState, Track
from native.contact_layer import (
    carrier_contact_options,
    defender_block_shed_options,
    defender_carrier_contact_options,
    offball_hand_options,
)
from native.play_options import directive_option, lane_reading_option, quick_pass_option
from native.prism_core import Menu, Option, proposed
from native.rulebook.handoff_block import (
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
from native.run import MatchDriver
from .config import RulebookConfigV3
from .port import RulebookPort


def _make_block_fixture(switches=('sustained_block',), b_strength=.70, b_blocking=.70, b_mass=230.,
                        b_agility=.70, d_strength=.70, d_blocking=.70, d_mass=230.,
                        d_agility=.70):
    rosters = rb3_control_rosters()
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
    """Integrate defender acceleration smoothly instead of resetting velocity each tick (A1 fix)."""
    s = p.m.s
    defender.target = target_xy
    dt = dt_ms / 1000.
    for _ in range(steps):
        p.rb317.update_blocks(steer=True)
        # Apply defender's own finite propulsion acceleration toward target_xy, preserving momentum.
        dx, dy = target_xy[0] - defender.x, target_xy[1] - defender.y
        dist = (dx * dx + dy * dy) ** .5 or 1.
        accel = defender.a.acceleration * .6
        defender.vx = max(-10., min(10., defender.vx + (dx / dist) * accel * dt))
        defender.vy = max(-10., min(10., defender.vy + (dy / dist) * accel * dt))
        p.rb317._drive_sustained(defender, dt, True, s.players['A:0'])
        defender.x += defender.vx * dt
        defender.y += defender.vy * dt
        if (blocker.id, defender.id) in p.rb317.engaged:
            blocker.x = defender.x - (blocker.radius + defender.radius + .05)
        s.now += dt_ms
        s.live_ms += dt_ms
        p.rb317.update_blocks(steer=False)


# ------------------------------------------------------------------ Part A Tests
def test_sustained_block_stalemate_holds_for_equal_players():
    p, carrier, blocker, defender = _make_block_fixture()
    start_x = defender.x
    _step_contest(p, blocker, defender, (carrier.x, carrier.y), steps=6, dt_ms=100)
    assert (blocker.id, defender.id) in p.rb317.engaged
    duration = p.m.s.live_ms - p.rb317.engaged[(blocker.id, defender.id)]
    assert duration >= 500
    assert defender.x >= start_x - 1.0
    assert p.rb317.sustained[(blocker.id, defender.id)]['outcome'] == 'stalemate'


def test_sustained_block_stronger_blocker_drives_weaker_defender_back():
    p, carrier, blocker, defender = _make_block_fixture(
        b_strength=.95, b_blocking=.95, b_mass=270.,
        d_strength=.45, d_blocking=.45, d_mass=195.
    )
    assert push_force_n(blocker) > push_force_n(defender) * 1.5
    start_x = defender.x
    _step_contest(p, blocker, defender, (carrier.x, carrier.y), steps=8, dt_ms=100)
    assert defender.x > start_x + .5
    assert any(ev['event'] == 'block_drive_back' for ev in p.m.e.log)


def test_sustained_block_agile_defender_sheds_laterally():
    p, carrier, blocker, defender = _make_block_fixture(
        switches=('sustained_block', 'contact_layer'),
        b_agility=.45, b_blocking=.55,
        d_agility=.98, d_strength=.70
    )
    assert defender_shed_speed_mps(defender) > mirror_speed_mps(blocker)
    defender.native_intent = ActionIntent('i-sh', 'd-sh', defender.id, 'press', carrier.id,
                                          (48., 56.), None, None, p.m.s.now, contact='shed', technique='swim')
    _step_contest(p, blocker, defender, (48., 56.), steps=10, dt_ms=100)
    shed_events = [ev for ev in p.m.e.log if ev['event'] == 'block_shed']
    assert any(ev['data'].get('outcome') == 'shed' for ev in shed_events)


def test_sustained_block_never_grips_or_pulls_retreating_defender():
    p, carrier, blocker, defender = _make_block_fixture()
    defender.target = (70., 50.)
    defender.vx, defender.vy = 4., 0.
    p.rb317.update_blocks(steer=True)
    vx_before = defender.vx
    p.rb317._drive_sustained(defender, .1, True, carrier)
    assert defender.vx == pytest.approx(vx_before)
    assert p.rb317.owns_pair(blocker.id, defender.id)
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
    play = Play('r1', 'A', 'LANE_IS', 'FREE', {}, {}, {}, {},
                receiver=receiver, start_ms=60000,
                lane_call=(50., ly, 1., 4.), lane_jobs=jobs)
    assert play.directive(receiver, carrier=receiver)[0] == 'LANE_CARRY'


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
    assert opt.intent.aim[1] == pytest.approx(54.)


def test_lane_reading_carrier_picks_open_gap_at_rating_one():
    base = ActionIntent('i', 'd', 'A:1', 'carry', None, None, None, None, 100)
    view = NS(
        athlete='A:1', team='A', role='field', holds_ball=True, x=45., y=50.,
        own_goal_x=0., attack_sign=1, delivered_ms=100, own_skills=(), individual_ratings=(),
        body=NS(vx=4., vy=0., z=0., height=2.4, reach=1.25, maximum_speed=31., acceleration=9., braking=12.),
        body_reach=(), registry_ratings=(('playmaking', 1.0),), core_entropy='seed/A:1/100',
        paired_fixes=('lane_reading',), cognition='native-rb/3', rb319='',
        play_directive=('LANE_CARRY', None, (50., 58., 1., 4.)),
    )
    opps = [
        Track('B:1', 'B', 'field', 50., 50., -3., 0., 100),
        Track('B:2', 'B', 'field', 51., 46., -3., 0., 100),
        Track('B:3', 'B', 'field', 51., 42., -3., 0., 100),
    ]
    belief = BeliefState('b', 'o', tuple(opps), (), 2000, None, None, ())
    lane_opt = lane_reading_option(view, belief, opps, base)
    assert lane_opt is not None and lane_opt.intent.aim[1] >= 56.
    congested = Option(proposed(base, 'carry', aim=(57., 50.)), 2.0, 'playmaking', 'carry:')
    picked = Menu(view).choose('carrier', [congested, lane_opt])
    assert picked.intent.aim == lane_opt.intent.aim


def test_quick_game_routes_offered_and_chosen_over_congested_carry():
    attackers = [f'A:{i}' for i in range(11)]
    spots, _ = setup_positions(attackers, 'A:0', 'A:1', 50., 1., 'N')
    routes = assign_quick_routes(attackers, 'A:0', 'A:1', spots, 50., 1., 100.)
    assert len(routes) == 4

    base = ActionIntent('i', 'd', 'A:1', 'carry', None, None, None, None, 100)
    target_id = sorted(routes)[0]
    view = NS(
        athlete='A:1', team='A', role='field', holds_ball=True, x=45., y=50.,
        own_goal_x=0., attack_sign=1, delivered_ms=100, own_control_ms=600,
        body=NS(vx=0., vy=0., z=0., height=2.4, reach=1.25, maximum_speed=31., acceleration=9., braking=12.),
        body_reach=(), status_indicators=(), paired_fixes=('quick_game',),
        cognition='native-rb/3', rb319='', max_throw_speed=80.,
        own_skills=(), individual_ratings=(), registry_ratings=(('playmaking', 1.0),),
        core_entropy='seed/A:1/100',
        play_directive=('QUICK_READ', None, tuple(sorted(routes))),
    )
    mate = Track(target_id, 'A', 'field', 54., 66., 4., 2., 100)
    opp = Track('B:1', 'B', 'field', 51., 50., -4., 0., 100)
    belief = BeliefState('b', 'o', (mate, opp), (), 2000, None, None, ())

    offered = chosen = 0
    for _ in range(5):
        opt = quick_pass_option(view, belief, [mate, opp], base)
        if opt is not None:
            offered += 1
            carry_swarm = Option(proposed(base, 'carry', aim=(57., 50.)), 5.0, 'playmaking', 'carry:')
            picked = Menu(view).choose('carrier', [carry_swarm, opt])
            if picked.intent.kind == 'pass' and picked.intent.target == target_id:
                chosen += 1
    assert offered == 5 and chosen == 5
    view.own_control_ms = 1800
    assert quick_pass_option(view, belief, [mate, opp], base) is None


# ------------------------------------------------------------------ Part B Tests
def test_b1_carrier_contact_offers_dodge_run_through_brace_and_picks_best():
    base = ActionIntent('i', 'd', 'A:1', 'carry', None, (55., 50.), None, None, 100)
    # Agile carrier with time to cut picks DODGE at evasion=1.0
    view = NS(
        athlete='A:1', team='A', role='field', holds_ball=True, x=48., y=50.,
        own_goal_x=0., attack_sign=1, delivered_ms=100, own_held=0, own_balance_load=0.,
        own_mass_kg=205., own_skills=(('strength', .55), ('agility', .95), ('balance', .75), ('ball_handling', .8)),
        body=NS(vx=6., vy=0., z=0., height=2.4, reach=1.25), body_height=(('B:1', 2.55),),
        status_indicators=(), paired_fixes=('contact_layer',),
        registry_ratings=(('evasion', 1.0),), core_entropy='seed/A:1/100',
    )
    threat = Track('B:1', 'B', 'field', 51.5, 50.2, -5., 0., 100)
    opts = carrier_contact_options(view, None, [threat], base, base_carry_value=3.0)
    assert {o.label for o in opts} == {'contact:dodge', 'contact:run_through', 'contact:brace'}
    picked = Menu(view).choose('carrier', opts)
    assert picked.label == 'contact:dodge'

    # Held carrier with high balance load picks BRACE at evasion=1.0
    view.own_held = 1
    view.own_balance_load = .82
    held_opts = carrier_contact_options(view, None, [threat], base, base_carry_value=3.0)
    assert {o.label for o in held_opts} == {'contact:run_through', 'contact:brace'}
    assert Menu(view).choose('carrier', held_opts).label == 'contact:brace'


def test_b2_defender_contact_offers_contain_drive_hit_stick_and_picks_best():
    base = ActionIntent('i', 'd', 'B:1', 'press', 'A:1', (50., 50.), None, None, 100)
    carrier = Track('A:1', 'A', 'field', 50., 4., 2., 0., 100)  # Pinned near sideline
    mate = Track('B:2', 'B', 'field', 53., 6., -2., 0., 100)     # Help nearby
    view = NS(
        athlete='B:1', team='B', role='field', holds_ball=False, x=51.8, y=4.5,
        own_goal_x=100., attack_sign=-1, delivered_ms=100, own_hold_target=None,
        own_balance_load=.1, own_mass_kg=210.,
        own_skills=(('strength', .60), ('tackling', .70), ('balance', .70)),
        body=NS(vx=-2., vy=0., z=0., height=2.4, reach=1.25), body_height=(('A:1', 2.65),),
        paired_fixes=('contact_layer',), registry_ratings=(('takedown', 1.0),), core_entropy='seed/B:1/100',
    )
    opts = defender_carrier_contact_options(view, [carrier, mate], base, carrier, 1.5)
    assert {o.label for o in opts} == {'contact:contain', 'contact:drive', 'contact:hit_stick'}
    assert Menu(view).choose('defense', opts).label == 'contact:contain'

    # Fast heavy defender closing hard on isolated open-field carrier picks HIT_STICK
    iso_carrier = Track('A:1', 'A', 'field', 50., 50., 0., 0., 100)
    view.x, view.y, view.own_mass_kg = 51.8, 50., 280.
    view.own_skills = (('strength', .95), ('tackling', .75), ('balance', .90))
    view.body = NS(vx=-14., vy=0., z=0., height=2.65, reach=1.35)
    view.body_height = (('A:1', 2.25),)
    hit_opts = defender_carrier_contact_options(view, [iso_carrier], base, iso_carrier, 1.5)
    assert Menu(view).choose('defense', hit_opts).label == 'contact:hit_stick'


def test_b3_defender_vs_blocker_picks_shed_or_fight_through():
    base = ActionIntent('i', 'd', 'B:1', 'press', 'A:0', (44., 50.), None, None, 100)
    carrier = Track('A:0', 'A', 'field', 44., 50., 0., 0., 100)
    blocker = Track('A:1', 'A', 'field', 49.5, 50., 0., 0., 100)
    view = NS(
        athlete='B:1', team='B', role='field', holds_ball=False, x=51.2, y=50.,
        own_goal_x=100., attack_sign=-1, delivered_ms=100, own_mass_kg=215.,
        own_skills=(('strength', .65), ('agility', .95), ('blocking', .70)),
        body=NS(vx=-4., vy=0., z=0., height=2.4, reach=1.25), body_height=(('A:1', 2.60),),
        status_indicators=(), paired_fixes=('contact_layer',),
        registry_ratings=(('defending', 1.0),), core_entropy='seed/B:1/100',
    )
    opts = defender_block_shed_options(view, [carrier, blocker], base, carrier, 1.5)
    assert any(o.label.startswith('contact:shed:') for o in opts)
    assert Menu(view).choose('defense', opts).label.startswith('contact:shed:')


def test_b4_offball_hand_to_hand_legal_push_and_hip_jockey():
    base = ActionIntent('i', 'd', 'A:2', 'position', None, (60., 50.), None, None, 100)
    opp = Track('B:2', 'B', 'field', 51.2, 50., 0., 0., 100)
    view = NS(
        athlete='A:2', team='A', role='field', holds_ball=False, x=50., y=50.,
        own_goal_x=0., attack_sign=1, delivered_ms=100, own_mass_kg=260.,
        own_skills=(('strength', .92), ('blocking', .85), ('agility', .65), ('balance', .85)),
        body=NS(vx=2., vy=0., z=0., height=2.55, reach=1.3), body_height=(('B:2', 2.25),),
        status_indicators=(), paired_fixes=('contact_layer',), zone_radius=20.,
        registry_ratings=(('playmaking', 1.0), ('live_ball_pursuit', 1.0)), core_entropy='seed/A:2/100',
    )
    opts = offball_hand_options(view, None, [opp], base, owner='playmaking', contest=False)
    assert {o.label for o in opts} == {'contact:offball_push', 'contact:offball_stab', 'contact:avoid'}
    picked = Menu(view).choose('support', opts)
    assert picked.label == 'contact:offball_push'
    assert picked.intent.contact not in ('wrap', 'grip', 'hold', 'pull')

    contest_opts = offball_hand_options(view, None, [opp], base, owner='live_ball_pursuit', contest=True)
    assert any(o.label == 'contact:hip_jockey' for o in contest_opts)


def test_identical_hashes_with_all_switches_off():
    rosters = rb3_control_rosters()
    cfg = RulebookConfigV3(roster_digests=tuple(rosters[t].digest for t in ('A', 'B')))
    d1 = MatchDriver(RulebookPort(1, cfg, rosters=rosters))
    d2 = MatchDriver(RulebookPort(1, cfg, rosters=rosters))
    for _ in range(40):
        d1.advance()
        d2.advance()
    assert d1.port.trace.hexdigest() == d2.port.trace.hexdigest()
