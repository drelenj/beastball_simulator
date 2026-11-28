from dataclasses import replace

import pytest

from native import blitz_archery as trial
from native import cognition as C
from native.edge_control import update
from native.roster import _header_map, rb3_control_rosters
from native.turnovers import boundary_risk, gate_contact
from .authorities import Authorities
from .config import RulebookConfigV3
from .port import RulebookPort
from .test_prism_core import core_port
from .test_rb332 import scene
from .test_rb338 import target_intent
from .test_rb34 import live


def build():
    rosters=rb3_control_rosters()
    cfg=RulebookConfigV3(roster_digests=tuple(r.digest for r in rosters.values()),
            archer_cycle=True,archer_budget='period',rb333=trial.SWITCHES)
    return RulebookPort(1,cfg,rosters=rosters)


def fire(port,pid,target):
    cmd=port.submit(target_intent(port,pid,target))['command']
    port.m.s.now=cmd.release_ms
    assert port.submit(target_intent(port,pid,target,'release_arrow',cmd.command_id))['status']=='accepted'
    port.archer_motor()


def test_public_budget_has_two_distinct_reset_scopes():
    law=Authorities(build().config)
    law.turnover('B')
    for i in range(5):
        assert law.arrow('A',True)['kind']=='arrow_release'
    assert law.arrow('A',True)['kind']=='arrow_denied'
    law.quotas['A']['freezes']=3
    law.turnover('A')
    law.turnover('B')
    assert law.remaining('A')==(5,2)
    law.enter_period(2)
    assert law.remaining('A')==(5,5)
    law.enter_period(5)
    assert law.remaining('A')==(5,3)
    law.quotas['B']['freezes']=2
    law.enter_period(6)
    assert law.remaining('B')==(5,3)


def test_release_checks_current_holder_and_charges_only_arrow_on_foul():
    p=build()
    s,e,archer,t=live(p)
    e.rb.quotas['A']['freezes']=4
    cmd=p.submit(target_intent(p,archer,t.id))['command']
    s.ball.carrier=t.id
    s.now=cmd.release_ms
    assert p.submit(target_intent(p,archer,t.id,'release_arrow',cmd.command_id))['status']=='accepted'
    p.archer_motor()
    assert not s.arrows
    assert e.rb.remaining('A')==(4,1)
    failed=[r['data']['failed'] for r in e.log if r['event']=='archery_target_diagnosis']
    assert failed==[['freeze_points']]
    assert any(r['event']=='foul' for r in e.log)


@pytest.mark.parametrize('receiver_at_release,carrier_at_impact,remaining,expected',[
    (True,False,2,2),(True,False,1,0),(False,True,2,2),(False,True,1,0),(False,False,1,1)])
def test_impact_price_uses_actual_victim_and_the_release_snapshot(receiver_at_release,carrier_at_impact,remaining,expected):
    p=build()
    s,e,archer,t=live(p)
    s.ball.carrier=None
    s.ball.mode=p.types.BallMode.PASS
    s.ball.intended=t.id if receiver_at_release else None
    fire(p,archer,t.id)
    arrow=s.arrows[-1]
    s.ball.intended=None
    s.ball.carrier=t.id if carrier_at_impact else None
    e.rb.quotas['A']['freezes']=5-remaining
    assert bool(e.freeze(t.id,arrow.id))==bool(expected)
    assert e.rb.remaining('A')[1]==remaining-expected
    assert not any(r['event']=='foul' for r in e.log)
    if not expected:
        assert e.log[-1]['data']['reason']=='insufficient_points'


def test_own_teammate_immune_even_for_direct_freeze_entry():
    p=build()
    s,e,archer,t=live(p)
    fire(p,archer,t.id)
    mate=next(q for q in s.players.values() if q.active and q.team=='A' and q.role=='field')
    mate.x,mate.y=50,50
    assert not e.freeze(mate.id,s.arrows[-1].id)
    assert e.rb.remaining('A')==(4,5)


def test_original_draw_deadline_survives_reaim():
    p=build()
    s,e,archer,t=live(p)
    first=p.submit(target_intent(p,archer,t.id))['command']
    limit=trial.draw_limit_ms(s.players[archer].a.strength)
    s.now=first.start_ms+limit-100
    other=s.ball.carrier
    second=p.submit(target_intent(p,archer,other,related=first.command_id))['command']
    assert second.start_ms==first.start_ms
    s.now+=100
    p.archer_motor()
    assert archer not in p.pending and s.players[archer].rb_archer_cycle is None
    assert e.rb.remaining('A')==(5,5)
    assert trial.draw_limit_ms(.9)>trial.draw_limit_ms(.55)


def test_view_receives_one_budget_and_bow_accuracy_has_two_names():
    p=build()
    s=p.m.s
    archer=next(q for q in s.players.values() if q.active and q.role=='archer')
    p.capture(s.now)
    s.now+=p.config.latency_ms
    view,belief=p.view(archer.id,s.now)
    assert view.archer_budgets is None and view.freezes_left is None and view.arrows_loaded is None
    assert view.archery_budget.remaining(archer.team)==(5,5)
    assert view.archery_budget.mean_possession_ms==11000
    assert p.view_from_json(C.view_to_json(view,belief))[0].archery_budget==view.archery_budget
    assert _header_map(None)['bow accuracy (rating)']==_header_map(None)['archery accuracy (rating)']


def test_shadow_price_has_zero_cost_at_surplus_and_increases_with_scarcity():
    assert trial.shadow_price(5,0,11000)==0
    assert trial.shadow_price(5,10000,11000)==0
    assert trial.shadow_price(2,200000,11000)>trial.shadow_price(5,200000,11000)>0


def test_turn_radius_capped_and_still_avoids_near_line(core_port):
    p=next(iter(core_port[0].m.s.players.values()))
    p.x=50
    for distance,want in ((5,True),(15,False)):
        p.y=distance+p.radius
        p.vx,p.vy=20.,0.
        used=update(p,.1,-10.,-1.,p.a.acceleration,None,.1075,3.,brake=False,turn=True,radius_only=True)
        assert used==want
        if want:
            assert p.vy>0


def test_stop_segment_starts_at_athlete_not_aim(core_port):
    _,v,_=scene(core_port)
    v=replace(v,x=98.,y=50.,body=replace(v.body,vx=10.,vy=0.,braking=10.),paired_fixes=('boundary_cross_y',))
    assert boundary_risk(v,(97.,60.))
    assert not boundary_risk(replace(v,paired_fixes=(*v.paired_fixes,'blitz_boundary_segments')),(97.,60.))


def test_release_cue_discards_only_an_older_course(core_port):
    from b1.emergence_intents import BallCourseBelief
    _,v,b=scene(core_port)
    at=v.delivered_ms-200
    t=C.Track('r','B','field',55.,50.,0.,0.,at)
    course=BallCourseBelief('p',at,v.delivered_ms,55.,50.,1.4,0.,0.,0.)
    v=replace(v,paired_fixes=('frame_freshness','takedown_gate','blitz_release_course'),
              ladder_data=(400,),release_cue='r',release_cue_ms=at+100,recognized_ball='held')
    b=replace(b,tracks=(t,),ball_course=course)
    i=C.ActionIntent('x','x',v.athlete,'tackle','r',(55.,50.),None,None,v.delivered_ms,contact='wrap')
    assert gate_contact(v,b,i).kind=='mark'
    assert gate_contact(replace(v,release_cue_ms=at-1),b,i).kind=='pursue'



def test_one_point_allows_aim_at_off_ball_receiver_but_impact_is_inert():
    port=build()
    state,engine,archer,receiver=live(port)
    state.ball.carrier=None
    state.ball.mode=port.types.BallMode.PASS
    state.ball.intended=receiver.id
    engine.rb.quotas['A']['freezes']=4
    fire(port,archer,receiver.id)
    assert len(state.arrows)==1 and engine.rb.remaining('A')==(4,1)
    assert not engine.freeze(receiver.id,state.arrows[0].id)
    assert engine.rb.remaining('A')==(4,1)
    assert not any(row['event']=='foul' for row in engine.log)


def test_period_end_refund_cannot_credit_more_than_allocation():
    port=build()
    state,engine,archer,receiver=live(port)
    fire(port,archer,receiver.id)
    engine.rb.quotas['A']['arrows']=0
    seen=[]
    emit=engine.emit
    def capture(event,rule,**data):
        if event=='arrow_inert' and data.get('reason')=='period_end_in_flight':
            seen.append(engine.rb.remaining('A'))
        return emit(event,rule,**data)
    engine.emit=capture
    engine.end_period()
    assert seen==[(5,5)]
    assert not state.arrows[0].live


def test_subagent_can_decline_its_only_target_without_adding_a_second_hold():
    from native.prism_core import Menu, Option
    from types import SimpleNamespace
    counts=[]
    for skill in (.55,.70,.90):
        hits=0
        for seed in range(200):
            view=SimpleNamespace(registry_ratings=(('archery',1.),('disruption',skill)),core_entropy=seed)
            menu=Menu(view)
            chosen=trial.choose_groups(menu,[Option(None,.12,'disruption','carrier')],
                                       [Option(None,0.,'archery','hold')])
            hits+=chosen.label=='carrier'
            actions=[o[0] for o in menu.records[-1]['options']]
            assert actions.count('hold')==1
            assert all('no_nomination' not in x for x in actions)
        counts.append(hits)
    assert counts[0]<counts[1]<counts[2]


def test_arcade_motor_leads_moving_track_without_rereading_opponent():
    port=build()
    state,engine,archer,target=live(port)
    cmd=port.submit(target_intent(port,archer,target.id))['command']
    state.now=cmd.release_ms
    intent=replace(target_intent(port,archer,target.id,'release_arrow',cmd.command_id),
                   aim=(50.,50.),aim_vel=(0.,3.))
    assert port.submit(intent)['status']=='accepted'
    # The target can move elsewhere in true state while the immutable aim stays fixed.
    target.x,target.y=52.,45.
    aims=[]
    ballistic=port.geom.ballistic
    def observe(start,aim,speed,g):
        aims.append(aim)
        return ballistic(start,aim,speed,g)
    port.geom.ballistic=observe
    try:
        port.archer_motor()
    finally:
        port.geom.ballistic=ballistic
    from math import hypot
    p=state.players[archer]
    assert aims[0][:2]==pytest.approx((50.,50.+3.*hypot(50.-p.x,50.-p.y)/port.config.arrow_speed))


@pytest.mark.parametrize('sign',(-1,1))
def test_stretch_requires_a_new_outward_crossing_from_the_current_hand(core_port,sign):
    from native.paired_policy import stretch_available
    _,view,_=scene(core_port)
    goal=100. if sign>0 else 0.
    v=replace(view,own_goal_x=100.-goal,attack_sign=sign,y=50.,holds_ball=True,
              rb3_carrier_moves_enabled=True,paired_fixes=('carry_finish','stretch_range'))
    offset=.35+.35*v.body.reach
    beside=replace(v,x=goal-sign*.05)
    assert stretch_available(beside,())
    flagged=replace(beside,paired_fixes=(*beside.paired_fixes,'blitz_stretch_crossing'))
    assert not stretch_available(flagged,())
    assert stretch_available(replace(flagged,x=goal-sign*(offset+.02)),())

@pytest.mark.parametrize('role', ('field', 'keeper'))
def test_recovery_aim_allows_a_safe_scoop_from_own_observation(core_port, role):
    from b1.emergence_intents import BallCourseBelief
    from native.rulebook.test_rb339 import player_with
    port, p = player_with(core_port, ('edge_aim', 'blitz_recovery_aim'), role)
    state = port.m.s
    state.phase = port.types.Phase.LIVE
    state.now = 500
    state.ball.carrier = None
    p.x, p.y, p.vx, p.vy = 2., 50.6, 0., 0.
    sighting = BallCourseBelief('observed', 200, 400, .45, 50.38, .11, 0., 0., 0.)
    port.course_beliefs[p.id] = sighting
    aim = (1., 50.6)
    admit = port.m.native_boundary_target
    assert admit(p, aim) == aim
    state.ball.x, state.ball.y, state.ball.z = 90., 90., 8.
    assert admit(p, aim) == aim
    assert admit(p, (1., 85.))[0] == 2.
    # An outward-moving athlete still needs his own stopping distance.
    p.vx = -8.
    assert admit(p, aim)[0] >= p.radius + 64 / (2*p.a.braking) + .5
    p.vx = 0.
    for invalid in (None, replace(sighting, z=2.), replace(sighting, captured_ms=-1000)):
        port.course_beliefs[p.id] = invalid
        assert admit(p, aim)[0] == 2.
