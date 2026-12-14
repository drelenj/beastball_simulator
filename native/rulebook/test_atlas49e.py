"""V2.2 legal calls, CHECK scenes, and belief-driven reads."""
from hashlib import sha256
import json
from types import SimpleNamespace as NS
import pytest

from audit.native.soak.run import CONFIGS, schedule
from native.play_options import levels_order, counter_direction
from . import test_atlas49d as scenes
from .adaptive import EB3_SHA, EB3_PRIOR, load
from .atlas import bucket
from .manual import take, deliver
from .playbook import (legal_calls, LEVELS, COUNTER, CARDS, GRID, SWITCH, CLOUD,
                       ROBBER, EXCHANGE, BASE_ZONE)
from .formation import lane_intruder, neutral_intruder


def test_prior3():
    data=EB3_PRIOR.read_bytes()
    assert sha256(data).hexdigest()==EB3_SHA
    table=json.loads(data)
    assert table['source_run']=='49206048137' and table['snaps']==39511
    assert table['games']==sorted(g['id'] for g in schedule())
    cells,_,w=load(v3=True)
    assert w=={s:v['n0'] for s,v in table['eb'].items()}
    keys=set()
    for x in (10,15,30,50,70,None):
        k='scrim' if x else 'snap40'
        a,d=legal_calls(k,x or 60,CONFIGS['FINAL4_K10_ATLAS_EB3'])
        for n in range(3):
            keys.update((bucket(k,x or 60,n),o[:2],v) for o in a for v in d)
    assert set(cells)==keys


@pytest.mark.parametrize('kind,x',[('scrim',10),('scrim',20),('scrim',21),('snap40',60)])
def test_pairs(kind,x):
    a,d=legal_calls(kind,x,(*scenes.PC3,'playbook4'))
    old,defense=legal_calls(kind,x,scenes.PC3)
    extra={('BUNCH',p,m) for pair in (LEVELS,COUNTER) if pair==LEVELS or kind=='scrim'
           for p,m in zip(pair,'NM')}
    assert set(a)==set(old)|extra
    expected={(align,sch,plan) for align,sch,plan in defense if (align,sch)!=('SET',BASE_ZONE)}
    if x>20:
        expected.update(('SET',s,'ARCHER_DEFAULT') for s in CARDS)
    assert set(d)==expected


@pytest.mark.parametrize('i',[0,1])
@pytest.mark.parametrize('pair,scheme,kind',[(LEVELS,CLOUD,'scrim'),(LEVELS,GRID,'snap40'),
    (COUNTER,EXCHANGE,'scrim'),(('CROSS',)*2,SWITCH,'scrim'),
    (('QUICK',)*2,ROBBER,'scrim'),(('FLOOD',)*2,GRID,'scrim'),
    (('READ',)*2,EXCHANGE,'scrim')])
def test_check(monkeypatch,i,pair,scheme,kind):
    monkeypatch.setattr(scenes,'PC3',(*scenes.PC3,'playbook4'))
    d=scenes.restart('BUNCH',pair[i],'NM'[i],'SET',scheme,kind)
    p=d.port
    row=p.atlas.pending
    assert not row['fallbacks']
    s=p.m.s
    assert lane_intruder(s,s.restart) is None and neutral_intruder(s,s.restart) is None
    m=row['slots']
    for n,(role,q) in enumerate(m['attack'].items(),1):
        marker=s.players[m['defense'][str(n)]]
        assert marker.y==s.players[q].y
        assert marker.x==(61 if kind=='snap40' else 56)+(3 if n==2 else 0)
    if scheme==GRID:
        assert len(set(p.active_play.anchors.values()))==9
    d.play(80)
    assert any(e['event']=='snap_hold_released' for e in p.m.e.log)
    assert not any(e['event']=='snap_violation' for e in p.m.e.log)
    jobs={e['data']['job'] for e in p.m.e.log if e['event']=='play_directive_decision'}
    if pair==LEVELS:
        assert 'LEVELS' in jobs
    if pair==COUNTER:
        assert 'COUNTER' in jobs


def test_switch():
    c=dict(roles=dict(A='a',F='f'),markers=dict(a=3,f=8),side=1,sent={},calls=[],received=set())
    tracks=dict(a=NS(y=52,vy=-4),f=NS(y=48,vy=4))
    take(c,3,tracks,0,200,set())
    deliver(c,199)
    assert not c['received']
    deliver(c,200)
    assert c['received']=={3}
    take(c,8,tracks,250,200,set())
    tracks['a'].y=47
    deliver(c,449)
    take(c,3,tracks,449,200,set())
    assert not c.get('swapped')
    deliver(c,450)
    tracks['a'].vy=0
    take(c,8,tracks,450,200,set())
    assert not c.get('swapped')
    tracks['a'].vy=-4
    take(c,3,tracks,451,200,set())
    assert c['swapped']


def test_helper_and_counter():
    v=NS(attack_sign=1,team='A',signals=NS(possession_ms=30000),
         own_control_ms=500,y=52,status_indicators=(),
         play_directive=('COUNTER',None,(50,1,'f','g','d')))
    t=NS(entity='x',team='B',role='field',x=58,y=65,vx=-1,vy=1)
    assert levels_order(v,[t],50,1,'b','c','f')[0]=='c'
    t.vx=1
    assert levels_order(v,[t],50,1,'b','c','f')[0]=='b'
    assert counter_direction(v,[t])=='weak'
    t.vy=0
    assert counter_direction(v,[t])=='strong'
