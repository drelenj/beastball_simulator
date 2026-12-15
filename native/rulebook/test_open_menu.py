"""RB-3.50d revised. Test existence at the last menu, independent of the winner."""
from dataclasses import replace
import pytest
from .test_rb348_read_handoff import scene,carrier_menu
from .attacks import CARDS
from .. import cognition_rb3 as rb, cognition as c, cognition_v3 as restart
from .. import read_handoff as rh, throw_search as search
from ..roster import max_throw_speed, throw_error_base_deg
from . import ball_material as bm
from .config import RulebookConfigV3

FLAGS=('pass_speed','arrival_lane','pass_clearance','projected_beliefs','read_handoff',
       'playbook22_attacks_v2','reach_by_ability','open_menu','throw_speed_search','stride_as_value')


def setup(sign,d=12.,power=1.,accuracy=.7):
    v,b=scene()
    x=20. if sign>0 else 80.
    v=replace(v,x=x,y=50.,attack_sign=sign,own_goal_x=0. if sign>0 else 100.,
              body=replace(v.body,x=x,y=50.,vx=0.,vy=0.),max_throw_speed=max_throw_speed(power),
              paired_fixes=FLAGS,own_control_ms=599,ball_material=bm.params(RulebookConfigV3),
              ladder_data=(0,7,(),3,(('A1',.7),),.4,(('A1',1.3),),throw_error_base_deg(accuracy)))
    mate=replace(b.tracks[0],x=x+sign*d,y=50.,vx=0.)
    return v,replace(b,tracks=(mate,))


@pytest.mark.parametrize('sign',(-1,1))
@pytest.mark.parametrize('d',(2.99,3,3.99,4,19.99,20,22,22.01,30,30.01,32,32.01,34,34.01,37))
def test_edges(sign,d):
    v,b=setup(sign,d)
    assert restart._throw_options(v,b,'test',v.x,v.y)[0]
    assert c._pass_options(v,b.tracks,[],True)
    for ms in (599,600):
        opts,_=carrier_menu(replace(v,own_control_ms=ms),b)
        assert 'pass:A1' in opts
    pos=100-v.own_goal_x-sign*d
    w=replace(v,x=pos,body=replace(v.body,x=pos))
    assert 'shoot:' in carrier_menu(w,b)[0]


@pytest.mark.parametrize('sign',(-1,1))
def test_pressure_feedback_exchange(sign,monkeypatch):
    v,b=setup(sign,1.)
    for share in (0.,-.1,.24,.25):
        t=replace(b.tracks[0],vx=sign*30*share)
        assert rh.eligible_reads(v,[t],None)
    v,b=setup(sign)
    b=replace(b,tracks=(*b.tracks,replace(b.tracks[0],entity='A2',y=54)),
              own_feedback=(('old','rejected_geometry:pass',999),))
    for time in (.99,1.):
        monkeypatch.setattr(rb,'pass_exit_s',lambda *_: time)
        assert {'pass:A1','pass:A2'}<=carrier_menu(replace(v,rb319='A4'),b)[0].keys()


@pytest.mark.parametrize('sign',(-1,1))
@pytest.mark.parametrize('name',CARDS)
@pytest.mark.parametrize('mode',('frozen','expired','failed_mesh'))
def test_ordinary_survives(sign,name,mode):
    v,b=setup(sign)
    ids={k:k for k in 'SRABCDEFGHJ'}
    ids['R']=v.athlete
    spec=(name,'R',v.x+sign*5,sign,1600 if mode=='expired' else 500,300,
          tuple(ids.items()),tuple(map(str,range(1,12))),mode=='failed_mesh',True,None,None,(),False)
    v=replace(v,play_directive=('ATTACK','E' if mode=='failed_mesh' else None,spec),
              status_indicators=((ids[CARDS[name].risk],'red'),) if mode=='frozen' else ())
    opts,_=carrier_menu(v,b)
    assert 'pass:A1' in opts


@pytest.mark.parametrize('sign',(-1,1))
def test_launch(sign,monkeypatch):
    v,b=setup(sign,37)
    low,_=setup(sign,37,.4,.4)
    for w in (v,low):
        assert search.feasible(w,37,w.max_throw_speed)==bool(bm.launch_for(
            (0,0,w.body.height*.62),(37,0,1.6),w.max_throw_speed,w.ball_material))
    assert search.feasible(v,37,v.max_throw_speed)
    assert not search.feasible(replace(low,max_throw_speed=low.max_throw_speed*.2),37,low.max_throw_speed*.2)
    def quality(v,d):
        return search.coverage(1.3,search.miss_width(v,d,40))
    assert quality(v,10)>quality(v,37)>quality(low,37)
    field=replace(b.tracks[0],team='B')
    keeper=replace(field,entity='K',role='keeper',y=47)
    monkeypatch.setattr(rb,'lane_margin',lambda v,a,*args:-10 if a.y>50 else 10)
    assert search.shots(v,[keeper,field])['aim'][1]<=50
@pytest.mark.parametrize('name',CARDS)
@pytest.mark.parametrize('mirror','NM')
def test_live_menu(name,mirror,monkeypatch):
    from . import test_atlas50b as live
    from audit.native.soak.run import CONFIGS
    monkeypatch.setattr(live,'PC6',(*live.PC6,*CONFIGS['FINAL4_K10_PC8'][-6:]))
    live.test_live(monkeypatch,name,mirror,'scrim')


def test_same_evidence_hidden_world(monkeypatch):
    from . import test_atlas49d as live
    from audit.native.soak.run import CONFIGS
    monkeypatch.setattr(live,'PC3',(*live.PC3,'playbook4','playbook22','zone_pursuit',
                                   'playbook22_attacks',*CONFIGS['FINAL4_K10_PC8'][-6:]))
    driver=live.restart('45 Bunch','Mesh','N','10-1-0 Set','MAN')
    port=driver.port
    frames=[]
    original=port.view
    def capture(*args,**kwargs):
        v,b=original(*args,**kwargs)
        if v and v.holds_ball and getattr(v,'play_directive',None) and v.play_directive[0]=='ATTACK':
            frames.append((v,b))
        return v,b
    monkeypatch.setattr(port,'view',capture)
    for _ in range(400):
        driver.advance()
        if frames:
            break
    v,b=frames[0]
    expected=c.decide(v,b)
    assert expected[1]['core_menus'][0]['stage']=='carrier'
    opponent=next(p for p in port.m.s.players.values() if p.team!=v.team and p.active)
    opponent.x,opponent.y=95-opponent.x,95-opponent.y
    opponent.native_individual=dict(opponent.native_individual,catching=.4,throw_accuracy=1.,reaction=.4)
    assert c.decide(v,b)==expected


def test_unknown_mesh_keeps_gap_and_outlet():
    v,b=setup(1)
    ids={k:k for k in 'SRABCDEFGHJ'}
    ids['R']=v.athlete
    spec=('Mesh','R',v.x+5,1,1600,300,tuple(ids.items()),tuple(map(str,range(1,12))),False)
    v=replace(v,play_directive=('ATTACK',None,spec))
    opts,r=carrier_menu(v,b)
    assert {'pass:A1','card_gap:0'}<=opts.keys()
    assert not r['attack_read']['preferred']
