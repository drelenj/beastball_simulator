"""Read-handoff behavior at perfect Playmaking and switch boundaries."""
from dataclasses import fields, replace

import pytest

from native import cognition as C, prism_lab, read_handoff as RH
from .port import RulebookView


def scene(runner_speed=22., defender=(53., 49., -9., 0.)):
    view, belief, _, _ = prism_lab.scene(1, 'playmaking', 1.)
    view = replace(view, x=50., y=50., core_entropy='read-handoff',
                   signals=replace(view.signals, possession_ms=30_000),
                   body=replace(view.body, x=50., y=50., vx=3.))
    view = RulebookView(**{f.name: getattr(view, f.name) for f in fields(view)},
                        paired_fixes=('read_handoff',), rb3_handoff_block_enabled=True,
                        read_team_speeds=(('A1', 30.),))
    runner = C.Track('A1', 'A', 'field', 48., 51.4, runner_speed, 0., 1000)
    rival = C.Track('B1', 'B', 'field', *defender, 1000)
    return view, replace(belief, tracks=(runner, rival), ball_course=None)


def carrier_menu(view, belief):
    _, record = C.decide(view, belief)
    return {label: points for label, owner, points, believed in record['core_menus'][0]['options']
            if owner == 'playmaking'}, record


def test_standing_teammate_gets_no_pressure_handoff():
    view, belief = scene(0.)
    belief = replace(belief, tracks=(replace(belief.tracks[0], x=50.), belief.tracks[1]))
    old, _ = carrier_menu(replace(view, paired_fixes=()), belief)
    new, _ = carrier_menu(view, belief)
    assert 'handoff:A1' in old
    assert all(not label.startswith(('read_give:', 'handoff:')) for label in new)


@pytest.mark.parametrize('defender,assignment,give_wins', [
    ((53., 49., -9., 0.), 'carrier', True),
    ((53., 47., 0., 14.), 'runner', False),
])
def test_stride_read_is_owned_by_playmaking(defender, assignment, give_wins):
    view, belief = scene(defender=defender)
    options, record = carrier_menu(view, belief)
    assert record['read_handoff']['reads'][0]['assignment'] == assignment
    assert (options['read_give:A1'] > options['read_keep']) == give_wins
    assert (options['read_give:A1'] < options['read_keep']) != give_wins


def test_no_immediate_handback_and_needs_reach_on_due():
    view, belief = scene()
    assert RH.eligible_reads(view, belief.tracks, (70., 50.))
    assert not RH.eligible_reads(replace(view, handed_by=('A1', 1999)), belief.tracks, (70., 50.))
    runner, rival = belief.tracks
    assert not RH.eligible_reads(view, (replace(runner, y=54.), rival), (70., 50.))
    quicker = replace(view, read_team_speeds=(('A1', 46.),))
    assert not RH.eligible_reads(quicker, belief.tracks, (70., 50.))


def test_run_by_aims_through_the_exchange_away_from_defender():
    view, belief = scene()
    carrier = RH.own_track(view)
    runner, rival = belief.tracks
    runner_view = replace(view, athlete=runner.entity, holds_ball=False, x=42., y=47.,
                          body=replace(view.body, x=42., y=47., vx=18.))
    option = RH.support(runner_view, (carrier, rival), carrier)
    assert option
    assert option[0][0] > carrier.x
    assert option[0][1] > 50.  # defender is on the other side


def test_screen_targets_nearest_legal_perceived_pursuer():
    view, belief = scene()
    runner, near = belief.tracks
    far = replace(near, entity='B2', x=57., y=51.4)
    view = replace(view, holds_ball=False, read_handoff_given=('A1', 50),
                   status_indicators=(('B1', 'red'),))
    assert RH.screen(view, (runner, near, far), runner)[0] == 'B2'
    assert RH.screen(replace(view, read_handoff_given=('A1', 2000)), (runner, near, far), runner) is None
    assert RH.screen(replace(view, status_indicators=()), (runner, near, far), runner)[0] == 'B1'


def test_keeper_with_ball_reads_the_same_stride_menu_with_retain_as_keep():
    view, belief = scene()
    options, _ = carrier_menu(replace(view, role='keeper'), belief)
    assert 'read_give:A1' in options and 'read_keep' in options


def test_read_run_time_uses_incoming_speed():
    view, _ = scene()
    moving = replace(view, body=replace(view.body, vx=20.))
    assert RH.carry_time(moving, 8., (1., 0.)) < RH.carry_time(view, 8., (1., 0.))


def test_runner_can_already_be_alongside_when_he_is_pulling_past():
    view, belief = scene(runner_speed=18.)
    view = replace(view, body=replace(view.body, vx=8.))
    runner, rival = belief.tracks
    reads = RH.eligible_reads(view, (replace(runner, x=50.2), rival), (70., 50.))
    assert reads and reads[0].runner == 'A1'
