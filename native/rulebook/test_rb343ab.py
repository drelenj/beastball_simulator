from types import SimpleNamespace as NS

import pytest

from audit.native.lab43.run import drive_scene, run
from b1.emergence_intents import BallCourseBelief
from native.cognition import ActionIntent
from native.play_options import directive_option
from native.rulebook.zone_residence import residence


def setup(offense='FREE', defense='MAN', mirror='N', scenario='R-opp10'):
    _, driver = drive_scene(scenario,offense,defense,mirror,1)
    port = driver.port
    s,e = port.m.s,port.m.e
    r = s.restart
    f = r.rs['formation']
    return driver,port,s,e,r,f


def snap(e, r, f):
    return e.restart_release(f['snapper'],(-12.,0.,1.),f['receiver'])


@pytest.mark.parametrize('team', ('A','B'))
def test_residence_starts_on_hold_end(team):
    _,port,s,e,r,f = setup()
    p = next(p for p in s.players.values() if p.active and p.role=='field' and p.team==team
             and p.id not in (f['receiver'],f['snapper']))
    for q in s.players.values():
        if q.role=='field' and q.id not in (p.id,f['receiver'],f['snapper']):
            q.y=20.
    p.y = 50. if team=='B' else 56.
    assert snap(e,r,f)
    assert e.zone(p.x,p.y) == s.own_zone('B')
    initial = s.live_ms
    s.live_ms += 800
    residence(port,initial)
    assert p.id not in e.residence
    e.emit('touch','test',player=f['receiver'])
    if team=='B':
        for pid in (f['snapper'],f['receiver']):
            s.players[pid].y=20.
    e.rb_hold_step(port)
    assert e.residence[p.id] == s.live_ms
    hold_end = s.live_ms
    s.live_ms += 4999
    residence(port,hold_end)
    assert not any(x['event']=='restart_awarded' and x['data']['reason']=='zone_residence' for x in e.log)
    assert not any(x.get('data',{}).get('reason')=='zone_unmarked' for x in e.log)
    s.live_ms += 1
    residence(port,hold_end+4999)
    expected = 'zone_residence' if team=='A' else 'zone_unmarked'
    assert any(x['data'].get('reason')==expected for x in e.log)


@pytest.mark.parametrize('team', ('A','B'))
def test_neutral_zone_before_snap_is_flagged(team):
    _,_,s,e,r,f = setup()
    intruder = next(p for p in s.players.values() if p.active and p.role=='field' and p.team==team
                    and p.id not in (f['receiver'],f['snapper']))
    intruder.x = r.x+2.
    assert not snap(e,r,f)
    row = next(x for x in e.log if x['event']=='snap_violation')
    assert row['rule']=='R2' and row['data']['player']==intruder.id
    assert row['data']['phase']=='pre_snap'
    assert s.restart.reason=='offside'


def test_r3_offensive_lane_violation_at_initiation():
    _,_,s,e,r,f = setup()
    p = next(p for p in s.players.values() if p.active and p.team=='A' and p.role=='field'
             and p.id not in (f['snapper'],f['receiver']))
    p.x,p.y = r.x-3.,50.
    assert not snap(e,r,f)
    row = next(x for x in e.log if x['event']=='snap_violation')
    assert row['rule']=='R3' and row['data']['player']==p.id


def test_hold_allows_lateral_movement_and_flags_crossing_before_touch():
    _,port,s,e,r,f = setup(scenario='R-50')
    assert snap(e,r,f)
    moving = next(p for p in s.players.values() if p.active and p.role=='field' and p.team=='B')
    moving.next_decision=0
    moving.vy=2.
    y=moving.y
    port.move[moving.id]=(moving.x,y+10.)
    port.step()
    assert moving.y>y and e.rb310_hold
    moving.x=r.x+f['zone']+.06
    moving.vx=-4.
    port.move[moving.id]=(r.x,moving.y)
    for _ in range(3):
        port.step()
        if s.restart is not None:
            break
    assert s.restart.reason=='offside'
    row = next(x for x in e.log if x['event']=='snap_violation')
    assert row['rule']=='R2' and row['data']['phase']=='flight'


@pytest.mark.parametrize('mirror', ('N','M'))
@pytest.mark.parametrize('defence', ('FREE','MAN'))
def test_jet_in_motion_at_legal_snap(mirror,defence):
    result=run('R-opp10','JET',defence,mirror,2)
    snap_record=next(x for x in result['jet'] if x['event']=='jet_snap')
    row=snap_record['data']
    assert row['position'][0]==pytest.approx(86.,abs=.2)
    assert (row['position'][1]>50.) == (mirror=='N')
    assert row['lane_clearance_m']>=.44
    assert row['motion_m']>10.0
    assert row['speed']>1. and row['motion_ms']>0
    assert 30000-snap_record['p_ms']==row['motion_ms']
    secured=next(x['data'] for x in result['jet'] if x['event']=='jet_snap_secure')
    assert secured['forward_m']==pytest.approx(1.,abs=.25)
    assert abs(secured['lateral_m'])<1.5
    assert any(x['event']=='jet_exchange' and x['data']['outcome']=='completed'
               for x in result['jet'])
    assert result['snap_violations']==[]


@pytest.mark.parametrize('job,reason', (
    ('MAN','my_man'), ('MAN','near_me'), ('ZONE','near_anchor'), ('ZONE','nearest'),
    ('MAN','loose'), ('ZONE','loose'), ('MAN','flight'), ('ZONE','flight'),
))
def test_yielded_directive_is_not_an_option_and_can_return(job,reason):
    actor='B:actor'
    base=ActionIntent('i','d',actor,'mark',None,(82.,60.),None,None,0)
    tracks=[NS(entity='A:man',team='A',role='field',x=78.,y=60.,vx=0.,vy=0.),
            NS(entity='A:carrier',team='A',role='field',x=40.,y=40.,vx=0.,vy=0.),
            NS(entity='B:mate',team='B',role='field',x=44.,y=40.,vx=0.,vy=0.)]
    view=NS(play_directive=(job,'A:man',(85.,60.)),athlete=actor,team='B',
            x=82.,y=60.,own_goal_x=100.,zone_radius=20.,delivered_ms=0,recognized_ball='held',registry_ratings=())
    record={'believed_carrier':('A:carrier','A')}
    belief=NS(ball_course=None)
    assert directive_option(view,belief,tracks,base,record)[0] is not None
    if reason=='my_man':
        record={'believed_carrier':('A:man','A')}
        tracks[0].x=60.
    if reason in ('near_me','near_anchor'):
        tracks[1].x,tracks[1].y=81.,60.
    if reason=='nearest':
        tracks=tracks[:2]
    if reason=='loose':
        view.recognized_ball='loose'
        record={}
    if reason=='flight':
        view.recognized_ball='pass'
        belief.ball_course=BallCourseBelief('course',0,0,70.,60.,1.4,25.,0.,0.)
        record={}
    assert directive_option(view,belief,tracks,base,record)==(None,True)


def test_vert_limit_is_one_metre_only_at_opp20():
    _,ordinary,*_=setup('VERT',scenario='R-50')
    _,goal_line,*_=setup('VERT',scenario='R-opp20')
    assert ordinary.active_play.vert_limit==21.
    assert goal_line.active_play.vert_limit==1.
