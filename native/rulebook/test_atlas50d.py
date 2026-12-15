"""Designer decisions in both strength frames, plus real formation and menu fixtures."""
from dataclasses import replace
from types import SimpleNamespace as NS
from unittest.mock import patch
import pytest

from native import pass_range as pr
from native.designer import cue_sheet, scan_allowed, wins
from native.designer_live import lead_ok
from native.roster import max_throw_speed, throw_error_base_deg
from . import test_atlas50b as old
from . import test_atlas50a as motion

FLAGS=('playbook22_attacks_v2','playbook22_designer_v1','pass_range_by_ability','read_staging_stride')


@pytest.fixture(params=(-1,1))
def read(request):
    sign=request.param
    def run(n,m,s=None,age=500,role='R',facts=None,kept=False):
        def mirror(rows):
            return {k:(x,sign*y,v,sign*w) for k,(x,y,v,w) in rows.items()}
        # First construct a world scene, then normalize it as the handler does.
        def frame(rows):
            return {k:(x,sign*(50+y-50),v,sign*w) for k,(x,y,v,w) in mirror(rows).items()}
        return [q['action'] for q in cue_sheet(n,role,frame(s or {}),frame(m),age,300,kept,facts or {}) if q['true']]
    return run


def test_leverage(read):
    for dx,want in [(-.51,'A'),(-.5,'A'),(0,None),(.5,'F')]:
        got=read('Mesh',{3:(dx,2,0,0),8:(0,20,0,0)},dict(A=(0,2,0,0),F=(0,20,0,0)),facts={('catch','A'):(0,2)})
        assert got==([] if want is None else [want])


def test_speed_boundaries(read):
    for speed in [.99,1,1.49,1.50,1.99,2]:
        assert (5 in read('Wedge',{3:(1,6,0,speed)}))==(speed>=1)
        s=dict(R=(0,0,0,0),D=(0,0,0,0))
        assert ('give' in read('Orbit',{8:(2,0,-speed,0)},s,facts=dict(meet=True,room=True)))==(speed>=1.5)
        assert ('E' in read('Relay',{6:(2,0,-speed,0)},s,role='B'))==(speed>=2)
        assert ('give' in read('Orbit',{8:(2,0,-speed,1)},s,facts=dict(meet=True,room=True)))==(speed>=1.5)
    # 8 is moving outward at the same time as closing on R.
    for speed in [1.5,2]:
        assert ('give' in read('Orbit',{8:(2,1,-speed,1)},dict(R=(0,1,0,0)),
                               facts=dict(meet=True,room=True)))==(speed==2)


def test_sort_and_clock(read):
    s=dict(C=(2,8,1,0),D=(2,5,1,0),F=(2,10,1,0),E=(2,12,1,0))
    m={5:s['D'],6:s['C']}
    assert read('Switch',m,s,facts=dict(released_D=True))==[5]
    for age in [1500,1501]:
        assert bool(read('Scissors',m,s,age,facts=dict(released_F=True)))==(age==1500)
    sc=old.script('Scissors')
    sc.delays={}
    for k,step in [('D',270),('F',340)]:
        assert old.wing(sc,k,x=-4,age=step-1,step=step)[2][0]==46
        assert old.wing(sc,k,x=-4,age=step,step=step)[2][0]==57+(4 if k=='F' else 0)
    assert scan_allowed(False,1200,300,.51,.2,False)
    for spent,age,ttc,mesh in [(True,1200,.51,False),(False,1201,.51,False),(False,1200,.50,False),(False,1200,.51,True)]:
        assert not scan_allowed(spent,age,300,ttc,.2,mesh)


def test_conflicts(read):
    m={i:(0,2,1 if i>=10 else 0,0) for i in (5,6,7,10,11)}
    assert 'D' not in read('Seam',m,dict(D=(2,2,1,0)))
    assert read('Screen',{7:(0,0,0,0)},role='F',facts={('path',7):0})==['S']
    assert 'G' not in read('Power',{},dict(G=(0,1,0,0),R=(2,2,0,0)))
    assert 'G' in read('Power',{},dict(G=(0,3,0,0),R=(2,2,0,0)))


def test_channel_and_missing(read):
    for margin in (.19,.20,None):
        m={5:(0,20,0,-1),6:(0,22,0,1)}
        facts=dict(race=margin,time_left=True,occupies=False)
        assert (19 in read('Channel',m,dict(C=(2,21,0,-1)),facts=facts))==wins(margin)
        for i in m:
            assert 19 not in read('Channel',{i:m[i]},dict(C=(2,21,0,-1)),facts=facts)
    for x in [.49,.5,5,5.01]:
        assert lead_ok((0,0),(10,0),(x,2))==(.5<=x<=5)


def test_relay_control(read):
    for event in ['touch','control']:
        sc=old.script('Relay')
        sc.snap=0
        sc.stage='R'
        p=NS(attack='A',receiver='R',jet=None,attack_ended=False,rails={},end=lambda *a:None)
        e=NS(s=NS(phase=NS(value='live'),now=200,ball=NS(mode=NS(value='passed'))),
             possession=NS(pp='A'),rb_port=NS(reflex_pending={}))
        sc.update(p,e,[dict(event='release',data=dict(kind='pass',target='B')),
                       dict(event=event,t_ms=200,data=dict(player='B'))])
        assert (sc.stage=='B')==(event=='control')
        if sc.stage=='B':
            assert read('Relay',{6:(0,1,0,-2)},dict(D=(0,0,0,0)),role=sc.stage)==['E']


@pytest.mark.parametrize('sign',[-1,1])
def test_range(sign):
    def view(power,accuracy,fatigue=1):
        return NS(max_throw_speed=max_throw_speed(power)*fatigue,ball_material=(.0005,.8,.5,1.),
                  ladder_data=((('W',1.4),),throw_error_base_deg(accuracy)),body_reach=(),paired_fixes=FLAGS)
    low,high=view(.4,.4),view(1,1)
    distance=abs(50+sign*37-50)
    # Physical impossibility of separating these fresh arms at 37 m.
    assert all(pr.reachable(v,distance) for v in (low,high))
    assert not pr.reachable(view(.4,.4,.25),distance)
    assert pr.envelope(40,low.ball_material)>pr.envelope(25,low.ball_material)
    assert pr.accuracy(low,'W',37,50)<pr.accuracy(low,'W',20,50)<pr.accuracy(high,'W',20,50)


@pytest.mark.parametrize('mirror','NM')
def test_motion(monkeypatch,mirror):
    monkeypatch.setattr(motion,'PC5',(*motion.PC5,'read_staging_stride'))
    d=motion.restart('45 Split',mirror,1,'scrim','BASE')
    row=d.port.atlas.pending
    d.play(240)
    assert row['staging']=='staged' and row['read']['meet']['relative_share']>=.25


@pytest.mark.parametrize('name',old.CARDS)
@pytest.mark.parametrize('mirror','NM')
def test_cards(monkeypatch,name,mirror):
    monkeypatch.setattr(old,'PC6',(*old.PC6,*FLAGS))
    for kind in ('scrim','snap40'):
        old.test_live(monkeypatch,name,mirror,kind)


@pytest.mark.parametrize('sign',[-1,1])
@pytest.mark.parametrize('name',old.CARDS)
def test_missing_menu(sign,name):
    # Spent scan, unseen marks and wings. No outlet may be created from an
    # empty track set. Go through the live handler, including Menu.choose.
    v,b=old.scene()
    roles={k:k for k in 'SR'+old.LETTERS}
    roles['R']=v.athlete
    spec=(name,'R',55,sign,500,300,tuple(roles.items()),tuple(map(str,range(1,12))),False,True,None,None,(),False)
    v=replace(v,body=replace(v.body,vy=sign),paired_fixes=(*v.paired_fixes,*FLAGS[:2]),
              play_directive=('ATTACK',None,spec),ladder_data=(400,7,((10,2),(20,3),(None,4)),3,(),.5))
    result=old.carrier_menu(v,replace(b,tracks=()))[1]['attack_read']
    assert any(c['unknown'] for c in result['cues'])
    assert result['choice'] in {'play:CARD:protect','play:CARD:5','play:CARD:0','play:CARD:14','play:CARD:20'}
    assert not result['choice'].endswith('give')


@pytest.mark.parametrize('sign',[-1,1])
def test_pressure_exact(sign):
    v,b=old.scene()
    roles={k:k for k in 'SR'+old.LETTERS}
    roles['R']=v.athlete
    spec=('Divide','R',55,sign,500,300,tuple(roles.items()),tuple(map(str,range(1,12))),False)
    v=replace(v,paired_fixes=(*v.paired_fixes,*FLAGS[:2]),
              play_directive=('ATTACK',None,spec),ladder_data=(400,7,((10,2),(20,3),(None,4)),3,(),.5))
    with patch('native.attack_options.rb.release_time_s',return_value=.2):
        for t in (.19,.20,.21):
            with patch('native.attack_options.rb.time_to_contact',return_value=t):
                result=old.carrier_menu(v,b)[1]['attack_read']
                assert result['pressure']==(t<.2)


# For each positive progression remove a required observation, one at a time.
# Expected fallback here is the next recognized action or no cue. The empty
# scene test above exercises the final protection/exit menu on every card.
def test_delete_observations(read):
    for name,marks,slots,facts,action,fallback in [
        ('Mesh',{3:(0,5,0,0),8:(2,-4,0,0)},dict(A=(1,5,0,0),F=(2,-4,0,0)),{},'A',[]),
        ('Orbit',{8:(2,0,-2,0)},dict(R=(0,0,0,0)),dict(meet=True,room=True),'give',[5]),
        ('Stick',{4:(0,3,0,1),5:(0,8,0,0)},dict(B=(2,2,0,0)),{},'B',[5]),
        ('Dagger',{5:(11,19,1,0),6:(10,20,0,0)},dict(C=(12,19,1,0),D=(11,20,0,-1)),{},'D',[]),
        ('Flood',{6:(2,21,0,0)},dict(E=(2,21,0,0)),{},'D',[]),
        ('Return',{4:(0,5,0,0),8:(2,0,-2,0)},dict(R=(0,0,0,0),B=(1,5,1,0)),dict(meet=True,room=True),'give',[5]),
        ('Switch',{5:(2,5,0,0),6:(2,5,0,0)},dict(C=(2,5,0,0),D=(2,9,0,0)),dict(released_D=True),'D',[]),
        ('Leak',{10:(2,7,1,0),11:(4,9,1,0)},dict(H=(2,7,1,0),J=(3,9,2,0)),dict(released_J=True),'J',[]),
        ('Divide',{3:(0,5,0,0)},dict(A=(1,6,0,0)),{},8,[]),
        ('Wheel',{8:(5,20,0,0)},dict(F=(4,20,0,0)),{('catch','F'):(5,20)},'G',[]),
        ('Wedge',{1:(2,0,-2,0)},dict(R=(0,0,0,0)),{},7,[]),
        ('Sweep',{8:(0,5,0,0),9:(2,0,-2,0)},dict(R=(0,0,0,0)),
         {('path',8):1,('path',9):1,'meet':True,'room':True},'give',[5]),
        ('Seam',{5:(2,3,1,0),6:(0,2,0,0),7:(2,4,1,0)},dict(D=(2,2,1,0)),{},'D',[5]),
        ('Mirror',{10:(0,-5,0,0)},dict(H=(2,-6,0,0)),{},'H',[]),
        ('Sail',{6:(8,5,0,0)},dict(C=(4,5,0,0)),{},'C',['E']),
        ('Glance',{9:(2,0,-2,0)},dict(R=(0,0,0,0)),dict(meet=True,room=True),'give',[5]),
        ('Scissors',{5:(2,5,0,0),6:(2,5,0,0)},dict(C=(2,5,1,0),D=(2,2,1,0)),dict(released_D=True),'D',[]),
        ('Screen',{8:(2,3,1,0)},dict(F=(1,3,0,0),E=(0,4,1,0)),{},'F',[]),
        ('Power',{4:(1,8,0,-1)},dict(A=(4,6,0,0)),{},18,[]),
        ('Boot',{2:(1,3,0,1),3:(1,3,-2,0),9:(1,3,-2,0)},dict(R=(0,0,0,1),A=(0,3,0,0)),
         {('path',3):0,('path',9):1,'room':True,'meet':True},'give',[14]),
        ('Channel',{5:(1,20,0,-1),6:(0,22,0,1)},dict(C=(1,20,0,-1)),dict(occupies=False,race=.2,time_left=True),19,[]),
        ('Relay',{4:(0,2,0,0)},dict(B=(1,2,0,0)),{},'B',['A']),
    ]:
        assert read(name,marks,slots,facts=facts)[0]==action,name
        for key in marks:
            assert read(name,{i:v for i,v in marks.items() if i!=key},slots,facts=facts)==(['A'] if (name,key)==('Mesh',8) else fallback),(name,key)
        for key in slots:
            if key=='R' or (name,key) in [('Power','A'),('Sail','C'),('Stick','B')]:
                continue  # Self is proprioceptive. Eligibility-only checks follow recognition.
            assert read(name,marks,{k:v for k,v in slots.items() if k!=key},facts=facts)==(['A'] if (name,key)==('Mesh',8) else fallback),(name,key)


@pytest.mark.parametrize('name',old.CARDS)
@pytest.mark.parametrize('mirror','NM')
def test_other_set_pairings(monkeypatch,name,mirror):
    """Complement the standard scrim/MAN and snap40/FREE scenes."""
    restart=old.live.restart
    def other(form,play,side,alignment,scheme,kind):
        return restart(form,play,side,alignment,'FREE' if kind=='scrim' else 'MAN',kind)
    monkeypatch.setattr(old.live,'restart',other)
    test_cards(monkeypatch,name,mirror)


@pytest.mark.parametrize('sign',[-1,1])
def test_actual_pitch_bracket(sign):
    from .ball_material import launch_for,path
    material=(.0005,.8,.5,1.)
    start=(50.,50.,1.6)
    for speed in (max_throw_speed(.4),max_throw_speed(1.),max_throw_speed(.4)/2):
        target=(50.+37*sign,50.,1.6)
        velocity,arrival=launch_for(start,target,speed,material)
        assert path((*start,*velocity),material,.1075,arrival,arrival)[-1][1:]==pytest.approx(target,abs=.00005)
