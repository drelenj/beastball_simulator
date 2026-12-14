"""One live alignment per mirror and restart, plus the 22 builder checks."""
from dataclasses import replace
from hashlib import sha256
import json
from types import SimpleNamespace as NS

import pytest

from audit.native.soak.run import CONFIGS,schedule
from native.attack_options import progression,channel_open
from . import test_atlas49d as live
from .adaptive import EB5_PRIOR,EB5_SHA,load,Posterior
from .attacks import CARDS, Script
from .book22 import LETTERS, SET
from .formation import lane_intruder,neutral_intruder
from .playbook import legal_calls
from .test_rb348_read_handoff import scene,carrier_menu

PC6=(*live.PC3,'playbook4','playbook22','zone_pursuit','playbook22_attacks')


def test_v5():
    data=EB5_PRIOR.read_bytes()
    assert sha256(data).hexdigest()==EB5_SHA
    t=json.loads(data)
    assert t['games']==sorted(g['id'] for g in schedule())
    assert t['source_run']=='49394881781' and t['snaps']==40011
    cells,_,weights=load(v5=True)
    assert weights['defence']==pytest.approx(636.2201596856218)
    assert weights['offence'] is None and Posterior(1.,1.).draw(None,None)==1.
    assert len(cells)==23714


def test_legal_cards():
    assert len(CARDS)==22
    for kind,d in [('scrim',10),('scrim',30),('snap40',60)]:
        pc=CONFIGS['FINAL4_K10_PC5']
        old,b=legal_calls(kind,d,pc)
        a,defense=legal_calls(kind,d,CONFIGS['FINAL4_K10_PC6'])
        assert a[:len(old)]==old and b==defense
        assert set(a[len(old):])=={(c.form,n,m) for n,c in CARDS.items() for m in 'NM'}
        assert (old,b)==legal_calls(kind,d,CONFIGS['FINAL4_K10_ATLAS_EB5'])


@pytest.mark.parametrize('name',CARDS)
@pytest.mark.parametrize('mirror','NM')
@pytest.mark.parametrize('kind',['scrim','snap40'])
def test_live(monkeypatch,name,mirror,kind):
    monkeypatch.setattr(live,'PC3',PC6)
    c=CARDS[name]
    d=live.restart(c.form,name,mirror,SET,'MAN' if kind=='scrim' else 'FREE',kind)
    p=d.port
    s=p.m.s
    r=p.atlas.pending
    assert not r['fallbacks'] and r['attack_card']['page']==c.page
    if c.motion:
        letter={'Orbit':'E','Return':'B','Sweep':'F','Glance':'B','Boot':'A'}[name]
        play=p.active_play
        assert r['runner']==letter and play.jet==r['labels']['attack'][letter]
        assert play.jet_lane[0]==play.receiver_spot[0]-2
        if name=='Boot':
            assert play.jet_origin[0]==(46 if kind=='scrim' else 36)
    assert lane_intruder(s,s.restart) is None and neutral_intruder(s,s.restart) is None
    for _ in range(400):
        d.advance()
        if r['attack_card']['end']:
            break
    log=p.m.e.log
    assert any(e['event']=='snap_hold_released' for e in log)
    assert not any(e['event']=='snap_violation' for e in log)
    assert r['staging']==('staged' if c.motion else 'stationary')
    if c.motion:
        assert r['snap_xy'][1]==pytest.approx(55 if mirror=='N' else 45,abs=.06)
    assert r['attack_card']['end']
    assert r['attack_card']['decisions']
    assert all(e['elapsed_ms']<4000 for e in r['attack_card']['decisions'])


def script(n):
    ids={k:k for k in 'SR'+LETTERS}
    labels=dict(attack=ids,defence={str(i):str(i) for i in range(1,12)})
    return Script(dict(offence=(CARDS[n].form,n,'N'),labels=labels,offence_name=n),50,1,1)


def wing(s,k,x=0,y=0,age=500,step=300,rx=-5,holder='R'):
    return s.wing(k,x,y,age,step,rx,0,(45,50),holder)


def plan(n,seen,marks,age=500,role='R',kept=False,channel=True):
    return progression(n,role,seen,marks,age,300,kept,channel)


def handler(n,role='R',runner=None,frozen='',defender=(70,50,0,0),speed=22,age=500):
    v,b=scene(runner_speed=speed,defender=defender)
    ids={k:k for k in 'SR'+LETTERS}
    ids[role]=v.athlete
    if runner:
        ids[runner]='A1'
    markers=tuple('B1' if i==8 else str(i) for i in range(1,12))
    spec=(n,role,55,1,age,300,tuple(ids.items()),markers,False)
    v=replace(v,play_directive=('ATTACK',ids.get(runner),spec),status_indicators=tuple((ids[k],'red') for k in frozen),
              ladder_data=(400,7,((10,2),(20,3),(None,4)),3))
    return carrier_menu(v,b)[1]


def test_mesh():
    s=script('Mesh')
    assert [wing(s,k)[2] for k in 'AF']==[(53,45),(56,55)]
    assert plan('Mesh',{'A':(3,1)},{3:(2,1,0,0)})[0]==('first','A')


def test_orbit():
    assert handler('Orbit',runner='E',defender=(60,50,-3,0))['planned_read']['choice']=='give'
    assert handler('Orbit',runner='E',defender=(60,50,-3,0),speed=0)['planned_read']['choice']!='give'
    assert handler('Orbit',runner='E',defender=(60,51,0,3))['planned_read']['choice']!='give'


def test_stick():
    s=script('Stick')
    assert wing(s,'B',x=5)[2]==(55,63)
    assert wing(s,'C',x=2)[2]==(52,90)
    assert plan('Stick',{},{4:(2,12,0,1)})[0]==('first','B')


def test_dagger():
    s=script('Dagger')
    assert wing(s,'C')[2]==(99,71)
    assert wing(s,'D',x=10)[2]==(99,80)
    assert wing(s,'D',x=11)[2]==(61,63)


def test_flood():
    s=script('Flood')
    assert [wing(s,k)[2] for k in 'CDE']==[(62,78),(57,85),(52,92)]
    assert [plan('Flood',{},{6:(8,22,v,0)})[0][1] for v in (-1,1)]==['D','E']


def test_return():
    assert plan('Return',{'J':(11,-37,-5,0)},{},kept=True)[0]==('first','J')
    assert plan('Return',{},{11:(2,-37,-2,0)},kept=True)[0]==('counter','H')


@pytest.mark.parametrize('n,k',[('Switch','D'),('Leak','J')])
def test_delays(n,k):
    s=script(n)
    assert wing(s,k,age=299)[2][0]==46
    assert wing(s,k,age=300)[2][0]>50
    assert wing(s,k,age=300,step=400)[2][0]==46


def test_divide():
    s=script('Divide')
    assert wing(s,'F',x=-4,y=-6)[2][0]<45
    assert wing(s,'F',x=-8,y=-6)[2][1]>50
    assert wing(s,'F',rx=-7)[0]=='BLOCK'
    assert wing(s,'F',rx=-4)[0]=='BLOCK'


def test_wheel():
    s=script('Wheel')
    assert wing(s,'F',y=-4)[2]==(50,30)
    assert wing(s,'F',y=-18)[2]==(62,30)
    assert plan('Wheel',{'F':(1,-18),'G':(4,-6)},{8:(5,-6,1,0)})[0][1]=='F'


def test_wedge():
    s=script('Wedge')
    assert wing(s,'C')==wing(s,'D')
    assert wing(s,'D')[0]=='LANE_DOUBLE'
    s.double.add('D')
    assert wing(s,'D')[0]=='QUICK_ROUTE' and wing(s,'C')[0]=='LANE_DOUBLE'


def test_sweep():
    assert CARDS['Sweep'].motion
    assert plan('Sweep',{},{8:(2,4,0,0),9:(4,-5,-1,0)})[0][1]=='give'
    assert plan('Sweep',{},{8:(2,4,0,0),9:(4,-5,0,-2)})[0][1]!= 'give'


def test_seam():
    assert [wing(script('Seam'),k)[2][0] for k in 'CEHJ']==[99]*4


def test_mirror():
    outside={10:(2,-30,0,1)}
    assert not plan('Mirror',{'H':(1,-25)},outside,age=299)
    assert plan('Mirror',{'H':(1,-25)},outside,age=300)[0][1]=='B'


def test_sail():
    assert [wing(script('Sail'),k)[2] for k in 'CDEF']==[(54,71),(62,81),(57,87),(52,93)]
    assert handler('Sail',frozen='C')['attack_read']['branch']=='exit'


def test_glance():
    assert plan('Glance',{'J':(3,-30)},{11:(4,-36,1,0)},kept=True)[0][1]=='J'
    assert handler('Glance',age=1501)['attack_read']['late']


def test_scissors():
    s=script('Scissors')
    assert wing(s,'D',age=300,step=295)[2]==(57,70)
    assert wing(s,'F',age=300,step=320)[2][0]==46
    assert wing(s,'F',age=320,step=320)[2]==(61,82)


def test_screen():
    s=script('Screen')
    assert wing(s,'F')[2][0]==49
    for k in 'DE':
        assert wing(s,k,holder='R')[0]=='QUICK_ROUTE'
        assert wing(s,k,holder='F')[0]=='LANE_SEAL_IN'


def test_power():
    s=script('Power')
    assert wing(s,'A',age=0)[0]=='LANE_LEAD'
    assert wing(s,'D',age=200)[0]=='QUICK_ROUTE'
    assert wing(s,'D',age=300)[0]=='LANE_LEAD'


def test_boot():
    assert CARDS['Boot'].motion
    assert plan('Boot',{},{4:(2,10,-3,1)},kept=True)[0][1]=='C'


def test_channel():
    assert wing(script("Channel"),"J")[2]==(50,12)
    v,b=scene()
    assert channel_open(v,(54,69),[])
    assert not channel_open(v,(54,69),b.tracks[1:])
    assert plan('Channel',{}, {},channel=False)==[('exit','B')]


def test_relay():
    s=script('Relay')
    s.snap=0
    s.stage='R'
    play=NS(attack='A',receiver='R',receiver_spot=(45,50),jet=None,attack_ended=False,rails={},end=lambda *args:None)
    engine=NS(s=NS(phase=NS(value='live'),now=200,ball=NS(mode=NS(value='passed'))),
              possession=NS(pp='A'),rb_port=NS(reflex_pending={}))
    s.update(play,engine,[dict(event='release',data=dict(kind='pass',target='B'))])
    assert s.waiting=='B' and s.stage=='R'
    assert s.job(play,NS(athlete='R',holds_ball=False,x=45.,y=50.),NS(tracks=()),220,300)[0]=='QUICK_ROUTE'
    s.update(play,engine,[dict(event='control',t_ms=300,data=dict(player='B'))])
    assert s.stage=='B' and s.waiting is None
    assert [plan('Relay',{},{6:(5,10,v,0)},role='B')[0][1] for v in (-1,1)]==['E','D']
    s.update(play,engine,[dict(event='release',data=dict(kind='pass',target='E'))])
    assert s.log['end']=='release'


@pytest.mark.parametrize('name',CARDS)
def test_frozen(name):
    r=handler(name,frozen=CARDS[name].risk)['attack_read']
    assert r['branch']=='exit' and r['frozen']


def test_pressure():
    r=handler('Stick',defender=(51,50,-6,0))['attack_read']
    assert r['pressure'] and r['branch']=='exit'


def test_link_never_transfers_a_read_on_an_interception():
    s=script('Relay')
    s.stage='R'
    play=NS(attack='A',receiver='R',jet=None,attack_ended=False,rails={},end=lambda *args:None)
    engine=NS(s=NS(phase=NS(value='live')))
    s.update(play,engine,[dict(event='release',data=dict(kind='pass',target='B')),
                          dict(event='control',data=dict(player='opponent'))])
    assert s.log['end']=='loss' and play.attack_ended and s.stage=='R'


def test_leverage_reps():
    seen={'D':(11,25),'C':(13,21),'B':(2,10)}
    assert plan('Dagger',seen,{5:(12,20,1,0),6:(10,26,0,0)})[0][1]=='D'
    assert plan('Dagger',seen,{5:(12,20,1,0),6:(12,18,0,0)})[0][1]=='B'
    assert plan('Divide',{},{4:(0,11,0,1)}) and not plan('Divide',{},{4:(0,11,0,-1)})
    assert plan('Seam',seen,{6:(2,25,0,0),7:(3,15,1,0),11:(3,-12,1,0)})[0][1]=='D'
    assert plan('Glance',{'J':(5,-24)},{11:(5,-16,0,0)},kept=True)[0]==('counter',5)
    assert plan('Boot',{},{2:(0,0,0,1)})[0][1]=='give'
    assert plan('Boot',{},{2:(0,0,0,-1)})[0][1]==14
    assert plan('Relay',seen,{4:(3,10,0,0)})[0]==('counter','A')
    assert plan('Relay',seen,{4:(1,10,0,0)})[0][1]=='B'
