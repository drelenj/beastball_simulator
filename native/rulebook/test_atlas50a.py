"""Independent table extraction and live formation checks for V2.2."""
from hashlib import sha256
import json
from types import SimpleNamespace as NS

import pytest
from audit.native.lab43.median import build
from audit.native.soak.run import CONFIGS,schedule
from native.oracle.scenes import SCHEMA,scene
from native.play_options import zone_job
from . import book22 as book
from .adaptive import EB4_PRIOR,EB4_SHA,load
from .formation import lane_intruder,neutral_intruder
from .manual import assignment
from .playbook import LEVELS,legal_calls
from .test_atlas49d import Fixed,PC3

PAGES = json.loads(EB4_PRIOR.with_name('pages.json').read_text())
PC5 = (*PC3,'playbook4','playbook22','zone_pursuit')


def test_prior4():
    data = EB4_PRIOR.read_bytes()
    assert sha256(data).hexdigest()==EB4_SHA
    table=json.loads(data)
    assert table['games']==sorted(g['id'] for g in schedule())
    assert table['source_run']=='49311671244' and table['snaps']==40579
    cells,_,weights=load(v4=True)
    assert len(cells)==6696
    assert weights=={s:r['n0'] for s,r in table['eb'].items()}


def restart(form,mirror,sign,kind,posture,concept='READ',distance=50):
    x = 40 if kind=='snap40' else 100-distance
    ends = {'A':0.,'B':100.} if sign>0 else {'A':100.,'B':0.}
    spec = dict(schema=SCHEMA,phase='dead',
                state=dict(period=1,now=60000,live_ms=60000,game_ms=540000,
                           possession_ms=30000,tackle_count=0,owner='A',ends=ends),
                restart=dict(team='A',x=x if sign>0 else 100-x,y=50.,kind=kind,reason='test',
                             rules=dict(tackler='B:field-02') if kind=='scrim' else {}))
    _,d = scene(spec,build=build(1,switches=PC5),record=False)
    p=d.port
    p.atlas.coaches = {'A':Fixed((form,concept,mirror)),
                       'B':Fixed((posture,'CHECK','ARCHER_DEFAULT'))}
    assert p.m.e.rb_form_restart()
    assert not p.atlas.pending['fallbacks']
    assert lane_intruder(p.m.s,p.m.s.restart) is None
    assert neutral_intruder(p.m.s,p.m.s.restart) is None
    return d


@pytest.mark.parametrize('i,form',tuple(enumerate(book.SHEETS)))
@pytest.mark.parametrize('mirror','NM')
@pytest.mark.parametrize('kind',['scrim','snap40'])
@pytest.mark.parametrize('sign',[1,-1])
def test_tables(i,form,mirror,kind,sign):
    posture='BASE' if sign==1 else 'STRENGTH'
    p=restart(form,mirror,sign,kind,posture).port
    row=p.atlas.pending
    xy=p.m.s.restart.rs['formation']['spots']
    x=row['spot'][0]
    a=row['labels']['attack']
    z=row['labels']['defence']
    page=PAGES[str(9+i*3)]
    ix=int((mirror=='M')!=(sign<0))
    assert xy[a['S']]==(x,50)
    assert xy[a['R']]==(x-sign*(10 if kind=='snap40' else 5),50)
    for j,k in enumerate(book.LETTERS):
        assert xy[a[k]]==(x-sign*page[2][j],page[ix][j])
    left=sum(sign*(xy[a[k]][1]-50)<0 for k in book.LETTERS)
    assert row['display_formation'][:2]==str(left)+str(9-left)
    assert row['runner']==page[3] and p.active_play.jet==a[page[3]]
    assert p.active_play.jet_lane==(xy[a['R']][0]-2*sign,45 if ix else 55)
    j=(2 if i>=5 else 0)+int(sign<0)
    assert row['resolved_front']==tuple(book.FRONTS)[j]
    page=PAGES[str(5+j)]
    for n in range(11):
        assert xy[z[str(n+1)]]==(x+sign*page[2+int(kind=='snap40')][n],page[ix][n])


@pytest.mark.parametrize('form',('45 Bunch','36 Twin'))
@pytest.mark.parametrize('posture',('BASE','STRENGTH'))
@pytest.mark.parametrize('mirror','NM')
def test_short(form,posture,mirror):
    d=restart(form,mirror,1,'scrim',posture,'JET',10)
    s=d.port.m.s
    row=d.port.atlas.pending
    depths=sorted({round(s.players[q].x-90,2) for q in row['labels']['defence'].values()})
    assert depths==[6.33,7.67,9]
    d.play(200)
    assert row['staging']=='staged'
    assert row['snap_xy']==pytest.approx((83,55 if mirror=='N' else 45),abs=.2)
    assert any(e['event']=='snap_hold_released' for e in d.port.m.e.log)
    assert not any(e['event']=='snap_violation' for e in d.port.m.e.log)


@pytest.mark.parametrize('form',book.SHEETS)
def test_motion40(form):
    d=restart(form,'N',1,'snap40','BASE')
    row=d.port.atlas.pending
    d.play(220)
    assert row['staging']=='staged'
    assert row['snap_xy']==pytest.approx((28,55),abs=.2)
    assert any(e['event']=='snap_hold_released' for e in d.port.m.e.log)
    assert not any(e['event']=='snap_violation' for e in d.port.m.e.log)


def test_levels_mirror():
    for sign in (1,-1):
        jobs=[]
        for side,play in zip('NM',LEVELS):
            p=restart('45 Bunch',side,sign,'scrim','BASE',play).port.active_play
            p.start_ms=0
            roles=p.card['roles']
            jobs.append({k:assignment(p,i,NS(holds_ball=k=='R'),NS(tracks=[]),None,0,200,[])
                         for k,i in roles.items()})
        for k,(job,target,aim) in jobs[0].items():
            b,t,pt=jobs[1][k]
            assert (b,t)==(job,target)
            if job=='QUICK_ROUTE':
                assert aim[0]==pt[0] and aim[1]+pt[1]==100
            elif job=='LEVELS':
                assert aim[1]==-pt[1] and aim[2:]==pt[2:]
            else:
                assert aim==pt


def test_pairs():
    for kind,d in [('scrim',10),('scrim',50),('snap40',60)]:
        a,b=legal_calls(kind,d,CONFIGS['FINAL4_K10_PC5'])
        assert len(set(a))==len(a) and len(set(b))==len(b)
        for f in book.SHEETS:
            assert all((f,'READ',m) in a for m in 'NM')
            assert ((f,'JET','N') in a)==(d==10)
            assert ((f,'VERT','M') in a)==(d>10)
        assert all(o not in ('JET','READ') for f,o,m in a if f=='OPEN')
        assert {c[0] for c in b}=={'OPEN',book.SET,'BASE','STRENGTH'}


def test_zone_fit_and_claim():
    play=NS(anchors={'d':(50,50),'mate':(30,50)})
    v=NS(team='B',body=None,signals=NS(direct_holder='c',ball_status='held'))
    def track(pid,x,vx=0):
        return NS(entity=pid,x=x,y=50,vx=vx,vy=0,role='field',team='B' if pid=='mate' else 'A')
    b=NS(tracks=[track('c',30,20),track('a',54)])
    job=('ZONE',None,(50,50))
    assert zone_job(play,'d',v,b,job)[0]=='FIT'
    b.tracks.append(track('mate',40))
    assert zone_job(play,'d',v,b,job)[:2]==('CLAIM','a')
    b.tracks.append(track('b',50))
    assert zone_job(play,'d',v,b,job)[:2]==('CLAIM','a')
    b.tracks[1].x=61
    assert zone_job(play,'d',v,b,job)[:2]==('CLAIM','b')


def test_legacy_defence_uses_six_rail_labels(monkeypatch):
    from . import test_atlas49d as scenes
    from .playbook import SWITCH
    monkeypatch.setattr(scenes,'PC3',PC5)
    p=scenes.restart('36 Trips','BLOCK','N',book.SET,SWITCH).port
    row=p.atlas.pending
    assert row['labels']['attack']==row['slots']['attack']
    assert row['labels']['defence']==row['slots']['defense']
    assert row['defence_name']==SWITCH


def test_grid_claim_off_ball_flight():
    v=NS(team='B',signals=NS(direct_holder=None,ball_status='held'))
    t=NS(x=50,y=55,entity='a',team='A',role='field')
    b=NS(tracks=[t])
    play=NS(anchors={})
    job=('ZONE',None,(48,55))
    assert zone_job(play,'d',v,b,job)[:2]==('CLAIM','a')
    v.signals.ball_status='pass_in_flight'
    b.ball_course=NS()
    from unittest.mock import patch
    with patch('native.turnovers.projected_course',return_value=(20,80)), \
         patch('native.cognition_rb3.flight_horizon',return_value=1):
        assert zone_job(play,'d',v,b,job)[0]=='COVER'
