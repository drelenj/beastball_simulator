"""Read-handoff behavior at perfect Playmaking and switch boundaries."""
from dataclasses import fields, replace

import pytest

from native import cognition as C, prism_lab, read_handoff as RH
from .port import RulebookView
from .run_calls import RunCalls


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


def test_no_immediate_handback_and_needs_reach_during_window():
    view, belief = scene()
    assert RH.eligible_reads(view, belief.tracks, (70., 50.))
    assert not RH.eligible_reads(replace(view, handed_by=('A1', 1999)), belief.tracks, (70., 50.))
    runner, rival = belief.tracks
    assert not RH.eligible_reads(view, (replace(runner, y=54.), rival), (70., 50.))
    quicker = replace(view, read_team_speeds=(('A1', 46.),))
    assert not RH.eligible_reads(quicker, (replace(runner, vx=13.), rival), (70., 50.))


def test_run_by_aims_through_the_exchange_away_from_defender():
    view, belief = scene(defender=(65., 49., 0., 0.))
    carrier = RH.own_track(view)
    runner, rival = belief.tracks
    runner_view = replace(view, athlete=runner.entity, holds_ball=False, x=42., y=47.,
                          body=replace(view.body, x=42., y=47., vx=18.))
    option = RH.support(runner_view, (carrier, rival), carrier)
    assert option
    assert option[0].aim[0] > carrier.x
    assert option[0].aim[1] > 50.  # defender is on the other side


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


def test_runner_at_thirty_percent_can_exchange_mid_window():
    view, belief = scene(runner_speed=9.)
    view = replace(view, body=replace(view.body, vx=-30.))
    runner, rival = belief.tracks
    runner = replace(runner, x=47.1, y=50.)
    window = RH.exchange_seconds(view)
    end = RH.projected(runner, view, window)
    reach = view.body.reach*2
    assert view.x-runner.x > reach
    assert end[0]-(view.x-30.*window) > reach
    result, = RH.eligible_reads(view, (runner,rival), (70.,50.))
    assert 0. < result.exchange_s < window
    assert result.gap_m < reach


def committed_view():
    view, belief = scene(defender=(80., 49., 0., 0.))
    carrier = RH.own_track(view)
    runner = replace(view, athlete='A1', holds_ball=False, x=42., y=47.,
                     signals=replace(view.signals, ball_status='carried'),
                     body=replace(view.body, x=42., y=47., vx=18.))
    rival = belief.tracks[1]
    plan, _ = RH.support(runner, (carrier,rival), carrier)
    deadline = runner.delivered_ms + round(1000*(plan.travel_s+RH.exchange_seconds(runner)))
    return replace(runner,read_run=RH.RunCommit(carrier.entity,deadline,plan)), carrier, rival, belief


def test_committed_runner_reaims_without_reentering_support_menu():
    view, carrier, rival, belief = committed_view()
    carrier = replace(carrier, y=51.)
    ball = C.Track(C.BALL,'ball','ball',carrier.x,carrier.y,0.,0.,1000)
    intent, record = C.decide(view, replace(belief, tracks=(carrier,rival,ball)))
    assert intent.kind == 'support' and intent.technique == 'run_by'
    assert intent.aim != view.read_run.plan.aim
    assert not record['core_menus']
    renewed = record['run_by_plan']
    expected = view.delivered_ms + round(1000 * (renewed.plan.travel_s + RH.exchange_seconds(view)))
    assert renewed.deadline_ms == expected != view.read_run.deadline_ms
    assert record['run_by_plan'].plan.side == view.read_run.plan.side


@pytest.mark.parametrize('reason', ['ball_released','carrier_changed','deadline','exchange_point_passed'])
def test_run_ends_on_first_applicable_condition(reason):
    view, carrier, _, _ = committed_view()
    holder = carrier.entity
    if reason == 'ball_released':
        view = replace(view,signals=replace(view.signals,ball_status='pass_in_flight'))
    elif reason == 'carrier_changed':
        holder = 'A:elsewhere'
    elif reason == 'deadline':
        view = replace(view,delivered_ms=view.read_run.deadline_ms)
    else:
        view = replace(view,x=view.read_run.plan.exchange[0]+1.,y=view.read_run.plan.exchange[1])
    assert RH.continue_run(view,view.read_run,holder,(carrier,)) == (None,reason)


def test_closest_telemetry_samples_inside_the_physics_step():
    from .run_by import closest

    record = closest((1000, (-2.,1.,0.), (6.,0.,0.,0.)),
                     (1100, (2.,1.,0.), (12.,0.,0.,0.)), 1100, 30., 1.)
    assert record == dict(t_ms=1050.,distance_m=1.,speed_share=.30,relative_mps=9.,forward_mps=9.)


def mesh_scene(caught=False):
    view, belief = scene(runner_speed=15.)
    view = replace(view, body=replace(view.body,vx=5.))
    runner, rival = belief.tracks
    # Set a 600 ms meet using the same linear forecast as the carrier.
    displacement = RH.projected(runner,view,.6)[0]-runner.x
    runner = replace(runner,x=view.x+view.body.vx*.6-displacement)
    calls = RunCalls(200)
    calls.send('run', 'A', runner.entity, view.athlete, 'test-run', 800, 1740,
               exchange_ms=1600, exchange=(53., 51.4))
    view = replace(view, read_run_calls=calls.heard('A', view.athlete, 1000)[0])
    if caught:
        reach = RH.RB.opp_reach(view,rival)
        rival = replace(rival,x=view.x+view.body.vx*.3,
                        y=view.y+reach+.5*RH.RB.TYPICAL_ACCEL*.3**2,vx=0.,vy=0.)
        return view, replace(belief,tracks=(runner,rival))
    return view, replace(belief,tracks=(runner,))


@pytest.mark.parametrize('caught', [False,True])
def test_mesh_choice_respects_defender_arrival(caught):
    view, belief = mesh_scene(caught)
    runner = belief.tracks[0]
    assert RH.forecast_meet(view,runner,RH.exchange_seconds(view)+RH.APPROACH_EXTRA_S).seconds == pytest.approx(.6)
    menu, record = carrier_menu(view,belief)
    assert ('mesh:A1' in menu) is not caught
    assert 'read_give:A1' not in menu
    if not caught:
        pair, aim = RH.mesh_options(view,belief.tracks,None)[0]
        assert aim == pytest.approx((53.,50.))
        assert menu['mesh:A1'] == max(pair.give,pair.keep)
        assert record['read_handoff_mesh']['offered'] == ['A1']


def test_runner_does_not_offer_or_continue_a_caught_carrier_mesh():
    view, carrier, rival, _ = committed_view()
    threatened = replace(rival,x=51.,y=49.,vx=-9.)
    assert RH.support(view,(carrier,rival),carrier) is not None
    assert RH.support(view,(carrier,threatened),carrier) is None
    assert RH.continue_run(view,view.read_run,carrier.entity,(carrier,threatened)) == (None,'carrier_caught')


def test_freeze_immunity_does_not_exclude_a_defender_from_the_mesh_check():
    view, belief = mesh_scene(caught=True)
    view = replace(view, signals=replace(view.signals, immune=('B1',)),
                   status_indicators=(('B1','amber'),))
    assert 'mesh:A1' not in carrier_menu(view, belief)[0]
    frozen = replace(view, status_indicators=(('B1','red'),))
    assert 'mesh:A1' in carrier_menu(frozen, belief)[0]


def test_mesh_read_is_scheduled_at_meet_minus_window_with_reflex_floor():
    view, belief = mesh_scene()
    intent, record = C.decide(view, belief)
    assert record['core_menus'][0]['choice'] == 'mesh:A1'
    assert intent.technique == 'mesh' and intent.wait_ms == 600
    commit = RH.schedule_mesh(view, intent.target, intent.wait_ms)
    assert commit.read_ms == commit.meet_ms - round(1000 * RH.exchange_seconds(view))
    assert RH.schedule_mesh(view, intent.target, 160).read_ms == view.delivered_ms + 305


def test_intermediate_decision_keeps_mesh_until_threat_or_read():
    view, belief = mesh_scene()
    mesh = RH.schedule_mesh(view, 'A1', 600, 'test-run')
    view = replace(view, read_mesh=mesh, delivered_ms=view.delivered_ms + 90)
    intent, record = C.decide(view, belief)
    assert (intent.kind, intent.technique, intent.target) == ('carry', 'mesh', 'A1')
    assert record['mesh_continue'] and not record['core_menus']
    threat = C.Track('B1', 'B', 'field', view.x, view.y+1., 0., 0., view.delivered_ms)
    _, record = C.decide(view, replace(belief, tracks=(*belief.tracks, threat)))
    assert record['mesh_end'] == 'carrier_caught'
    scheduled = replace(view, delivered_ms=mesh.read_ms)
    _, record = C.decide(scheduled, belief)
    assert record['mesh_end'] == 'read_due'
    assert record['core_menus'][0]['stage'] == 'carrier'


def test_uncalled_runner_has_only_the_immediate_opportunity_path():
    view, belief = mesh_scene()
    assert 'mesh:A1' in carrier_menu(view, belief)[0]
    view = replace(view, read_run_calls=())
    assert 'mesh:A1' not in carrier_menu(view, belief)[0]
    runner = replace(belief.tracks[0], x=view.x-1.)
    options, record = carrier_menu(view, replace(belief, tracks=(runner,)))
    assert 'read_give:A1' in options
    assert record['read_handoff']['path'] == 'immediate'


def test_call_respects_delivery_cancel_and_expiry():
    view, belief = mesh_scene()
    calls = RunCalls(200)
    calls.send('run', 'A', 'A1', view.athlete, 'r', 800, 1800, exchange_ms=1660, exchange=(54.,50.))
    calls.send('cancel', 'A', 'A1', view.athlete, 'r', 810, 810)
    for now, offered in ((999, False), (1000, True), (1009, True), (1010, False)):
        delivered, _ = calls.heard('A', view.athlete, now)
        menu, _ = carrier_menu(replace(view, delivered_ms=now, read_run_calls=delivered), belief)
        assert ('mesh:A1' in menu) is offered
    expired = replace(view.read_run_calls[0], expires_ms=view.delivered_ms - 1)
    assert 'mesh:A1' not in carrier_menu(replace(view, read_run_calls=(expired,)), belief)[0]
    assert not calls.heard('B', view.athlete, 1010)[0]


def test_mesh_answer_holds_the_runner_past_the_previous_deadline():
    view, carrier, rival, _ = committed_view()
    now = view.delivered_ms
    commit = view.read_run._replace(call_id='r', deadline_ms=now)
    calls = RunCalls(200)
    calls.send('answer', 'A', view.athlete, carrier.entity, 'r', now-210, now+340, read_ms=now+200)
    _, answer = calls.heard('A',view.athlete,now,'r')
    assert RH.continue_run(view,commit,carrier.entity,(carrier,rival)) == (None,'deadline')
    keep, reason = RH.continue_run(replace(view,read_mesh_answer=answer),commit,carrier.entity,(carrier,rival))
    assert keep is not None and reason is None
    assert RH.run_deadline(commit,answer,now) == now+340


def test_mesh_uses_a_called_acceleration_forecast_and_read_uses_observed_speed():
    view, belief = mesh_scene()
    runner = replace(belief.tracks[0], x=46.4, y=50., vx=3.)
    call = replace(view.read_run_calls[0], exchange=(50., 50.))
    view = replace(view, read_run_calls=(call,), read_team_drive=(('A1',(10.,10.)),),
                   body=replace(view.body, vx=0.))
    belief = replace(belief, tracks=(runner,))
    forecast = RH.forecast_call(view, call, runner, belief.tracks)
    assert runner.vx / RH.top_speed(view, runner) == pytest.approx(.1)
    assert forecast.meet.seconds == pytest.approx(.6)
    assert forecast.speed_share == pytest.approx(.3)
    assert forecast.relative_mps == pytest.approx(9.)
    assert forecast.meet.gap == pytest.approx(0.)
    menu, record = carrier_menu(view, belief)
    assert 'mesh:A1' in menu and record['read_handoff_mesh']['meet_in_ms'] == 600
    assert 'mesh:A1' not in carrier_menu(replace(view, read_run_calls=()), belief)[0]

    commit = RH.schedule_mesh(view, 'A1', 600, call.run_id)
    at_read = replace(view, delivered_ms=commit.read_ms, read_mesh=commit)
    slow = replace(runner, x=50., captured_ms=commit.read_ms)
    menu, record = carrier_menu(at_read, replace(belief, tracks=(slow,)))
    assert record['mesh_end'] == 'read_due'
    assert 'read_give:A1' not in menu
    assert 'read_handoff' not in record


def test_called_mesh_is_not_offered_if_reflex_time_exceeds_time_to_meet():
    view, belief = mesh_scene()
    call = replace(view.read_run_calls[0], exchange_ms=1250, exchange=(51.25,50.))
    view = replace(view, read_run_calls=(call,))
    forecast = RH.forecast_call(view, call, belief.tracks[0], belief.tracks)
    assert forecast.failure is None
    assert RH.schedule_mesh(view,'A1',250).read_ms > call.exchange_ms
    menu,_ = carrier_menu(view,belief)
    assert 'mesh:A1' not in menu
    assert RH.call_offer_failure(view,forecast) == 'read_after_meet'


def test_run_uses_delivered_catch_cue_and_still_ends_on_the_next_release():
    from types import SimpleNamespace
    from .read_ball import ReadBallSignals

    view, carrier, rival, _ = committed_view()
    view = replace(view,signals=replace(view.signals,ball_status='pass_in_flight'))
    commit = view.read_run
    signals = ReadBallSignals(200)
    frame = SimpleNamespace(captured_ms=750,read_ball=('passed',None))
    log = [
        dict(id=1,event='release',t_ms=720,ball_mode='passed',carrier=None),
        dict(id=2,event='control',t_ms=800,ball_mode='carried',carrier=carrier.entity),
        dict(id=3,event='release',t_ms=850,ball_mode='passed',carrier=None),
    ]
    signals.advance(log,999)
    before_delivery = replace(view,delivered_ms=999,read_ball_cue=signals.cue(frame))
    assert RH.continue_run(before_delivery,commit,carrier.entity,(carrier,rival)) == (None,'ball_released')
    signals.advance(log,1000)
    after_catch = replace(view,read_ball_cue=signals.cue(frame))
    kept,reason = RH.continue_run(after_catch,commit,carrier.entity,(carrier,rival))
    assert kept is not None and reason is None
    # A frame during the direct-possession threshold can still say "pass".
    threshold_frame = SimpleNamespace(captured_ms=810,read_ball=('carried',carrier.entity))
    assert RH.run_release_status(replace(view,read_ball_cue=signals.cue(threshold_frame)),commit) == 'superseded'
    signals.advance(log,1050)
    after_release = replace(view,delivered_ms=1050,read_ball_cue=signals.cue(frame))
    assert RH.continue_run(after_release,commit,carrier.entity,(carrier,rival)) == (None,'ball_released')


@pytest.mark.parametrize(('technique','kind'), [('jet_handoff','planned'), ('read_handoff','opportunity')])
def test_completion_keeps_kind_for_pending_exchanges_without_saved_tag(technique, kind):
    from .test_rb317 import live

    port, giver, receiver, _ = live()
    port.paired_fixes = ('read_handoff',)
    port.rb317.read_gives = {}
    port.rb317.read_witness = None
    intent = C.ActionIntent(giver.id+'/'+technique, 'forced', giver.id, 'handoff', receiver.id,
                            None, None, None, port.m.s.now, technique=technique, wait_ms=135)
    command = port.submit(intent)['command']
    del port.pending[giver.id]['handoff_kind']
    port.m.s.now = command.release_ms
    port.ball_motor()
    events = [(row['event'], row['data']['kind']) for row in port.m.e.log
              if row['event'] in ('handoff_start', 'handoff_complete')]
    assert events == [('handoff_start',kind), ('handoff_complete',kind)]
