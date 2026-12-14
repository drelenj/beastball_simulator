"""RB-3.49d live restart and prior checks."""
from dataclasses import asdict
from hashlib import sha256
import json

import pytest

from audit.native.lab43.median import build
from audit.native.soak.run import CONFIGS, CONTACT_SWITCHES, schedule
from native.oracle.scenes import SCHEMA, scene
from .adaptive import EB2_PRIOR, EB2_SHA, load
from .atlas import Coach, bucket
from .formation import lane_intruder, neutral_intruder
from .playbook import FORMATIONS, legal_calls

BASE = (*CONTACT_SWITCHES, 'read_handoff')
PC3 = (*BASE, 'play_calls', 'playbook2', 'playbook3')


class Fixed(Coach):
    def __init__(self, call):
        super().__init__()
        self.call = call

    def choose(self, public_state, legal_calls, rng):
        return self.call


def restart(form, play='FREE', mirror='N', alignment='OPEN', scheme='FREE', kind='scrim', spot=50.):
    x = 40. if kind=='snap40' else spot
    spec = dict(schema=SCHEMA, phase='dead',
                state=dict(period=1,now=60000,live_ms=60000,game_ms=540000,
                           possession_ms=30000,tackle_count=0,owner='A',ends={'A':0.,'B':100.}),
                restart=dict(team='A',x=x,y=50.,kind=kind,reason='test',
                             rules=dict(tackler='B:field-02') if kind=='scrim' else {}))
    _,driver = scene(spec,build=build(1,switches=PC3 if form else BASE),record=False)
    port = driver.port
    if form:
        port.atlas.coaches = {'A':Fixed((form,play,mirror)),
                              'B':Fixed((alignment,scheme,'ARCHER_DEFAULT'))}
    assert port.m.e.rb_form_restart()
    return driver


@pytest.mark.parametrize('kind', ['scrim','snap40'])
def test_open_free_reproduces_no_calls(kind):
    base = restart(None,kind=kind)
    called = restart('OPEN',kind=kind)
    a,b = base.port,called.port
    assert b.active_play is None and not b.atlas.pending['fallbacks']
    assert a.m.s.restart.rs['formation']==b.m.s.restart.rs['formation']
    if kind=='scrim':
        assert a.m.s.restart.rs['formation']['spots']['B:field-02']==(55.5,50.)
    for _ in range(400):
        base.advance()
        called.advance()
        if b.atlas.records:
            assert a.m.e.log==b.m.e.log
            break  # The next formation can have a different call.
        assert a.m.s.now==b.m.s.now
        assert json.dumps(asdict(a.m.s.ball),default=str)==json.dumps(asdict(b.m.s.ball),default=str)
        assert a.move==b.move
        assert all(asdict(p)==asdict(b.m.s.players[pid]) for pid,p in a.m.s.players.items())
        assert a.m.e.log==b.m.e.log
    assert b.atlas.records and a.intents==b.intents
    assert any(r['event']=='snap_hold_released' for r in b.m.e.log)


@pytest.mark.parametrize('form,scheme,play',[('SPREAD','FREE','VERT'),('TRIPS','MAN','CROSS')])
@pytest.mark.parametrize('mirror','NM')
@pytest.mark.parametrize('kind', ['scrim','snap40'])
def test_authored_mirrors(form,scheme,play,mirror,kind):
    driver = restart(form,play,mirror,'SET',scheme,kind)
    port = driver.port
    s = port.m.s
    row = port.atlas.pending
    assert row['formation']==form and row['alignment']=='SET' and not row['fallbacks']
    assert row['codex_proposed']['formation']
    f = s.restart.rs['formation']
    assert lane_intruder(s,s.restart) is None and neutral_intruder(s,s.restart) is None
    rails = FORMATIONS[form]['strong']+FORMATIONS[form]['weak']
    actual = sorted((p.x,p.y) for p in s.players.values() if p.active and p.team=='A'
                    and p.role=='field' and p.id not in (f['snapper'],f['receiver']))
    assert actual==sorted((f['line_x']-1,y if mirror=='N' else 100-y) for y in rails)
    driver.play(30)
    events = port.m.e.log
    assert any(e['event']=='snap_hold_released' for e in events)
    assert not any(e['event']=='snap_violation' for e in events)
    job = 'VERT' if play=='VERT' else 'QUICK_ROUTE'
    assert any(e['event']=='play_directive_decision' and e['data']['job']==job
               and e['data']['chosen'] for e in events)


def test_open_marks_and_jobs_do_not_replace_placement():
    old = restart(None).port.m.s.restart.rs['formation']
    for play in ('VERT','BLOCK','QUICK','LANE_OW','CROSS','FLOOD'):
        d = restart('OPEN',play,'M','OPEN','BASE_ZONE')
        p = d.port.active_play
        assert p and d.port.m.s.restart.rs['formation']==old
        assert len(p.anchors)==9 and len(set(p.marks.values()))==11
        if play in ('QUICK','CROSS','FLOOD'):
            assert len(p.quick_routes)==(3 if play=='FLOOD' else 4)
        if play=='LANE_OW':
            assert len(p.lane_jobs)==9
    assert restart('OPEN','READ').port.atlas.pending['fallbacks']=={'offence':'illegal_call'}


@pytest.mark.parametrize('kind,distance',[('scrim',10),('scrim',20),('scrim',50),('snap40',60)])
def test_legal_pairs(kind,distance):
    attack,defence = legal_calls(kind,distance,PC3)
    expected = {'FREE','BLOCK','LANE_IS','LANE_OS','LANE_IW','LANE_OW','QUICK','CROSS','FLOOD'}
    if distance>10:
        expected.add('VERT')
    motions = {'READ'} if kind=='scrim' else set()
    if distance==10:
        motions.add('JET')
    assert set(attack)=={(f,p,m) for f in ('BUNCH','SPREAD','TRIPS','OPEN')
                         for p in (expected if f=='OPEN' else expected|motions) for m in 'NM'}
    schemes = {'FREE','MAN'} if distance<=20 else {'FREE','MAN','BASE_ZONE','ZONE_DROP'}
    assert set(defence)=={(a,s,'ARCHER_DEFAULT') for a in ('SET','OPEN') for s in schemes}


def test_prior_v2_source_and_domain():
    raw = EB2_PRIOR.read_bytes()
    assert sha256(raw).hexdigest()==EB2_SHA
    table = json.loads(raw)
    assert table['source_run']=='49177506089'
    assert table['games']==sorted(g['id'] for g in schedule())
    assert table['snaps']==40467
    cells,epv,weights = load(v2=True)
    assert weights=={k:v['n0'] for k,v in table['eb'].items()}
    expected = set()
    for kind in ('scrim','snap40'):
        for distance in (10,15,30,50,70) if kind=='scrim' else (60,):
            att,defn = legal_calls(kind,distance,CONFIGS['FINAL4_K10_ATLAS_EB2'])
            assert all(a[0]=='BUNCH' for a in att) and all(d[0]=='SET' for d in defn)
            for n in range(3):
                b = bucket(kind,distance,n)
                assert b in epv
                expected.update((b,a[:2],d) for a in att for d in defn)
    assert set(cells)==expected


@pytest.mark.parametrize('form',['SPREAD','TRIPS'])
@pytest.mark.parametrize('mirror','NM')
@pytest.mark.parametrize('play,spot',[('READ',50.),('JET',90.)])
def test_motion_wing_has_the_original_runway(form,mirror,play,spot):
    driver = restart(form,play,mirror,'OPEN','MAN',spot=spot)
    p = driver.port.active_play
    assert p.jet_origin==(spot-1,63. if mirror=='N' else 37.)
    driver.play(60)
    log = driver.port.m.e.log
    snap = next(r for r in log if r['event']=='jet_snap')
    assert snap['data']['lane_clearance_m'] >= 0.
    assert any(r['event']=='snap_hold_released' for r in log)
    assert not any(r['event']=='snap_violation' for r in log)
