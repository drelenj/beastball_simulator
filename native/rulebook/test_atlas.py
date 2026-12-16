from dataclasses import fields, is_dataclass

import pytest

from audit.native.atlas.league_table import build as league_table
from audit.native.lab43.median import build
from audit.native.soak.run import CONTACT_SWITCHES, CONFIGS, DEFAULT_CONFIG, FINAL4
from native.oracle.snapshot import capture, restore
from .atlas import Coach, RandomCoach, bucket, stream
from .playbook import legal_calls

FLAGS = (*CONTACT_SWITCHES,'read_handoff','play_calls')


def test_config_and_buckets():
    assert DEFAULT_CONFIG == 'FINAL5_K10'
    assert CONFIGS[DEFAULT_CONFIG] == (*FINAL4,'read_staging_stride')
    assert CONFIGS['FINAL4_K10'] == CONFIGS['FINAL3_K10_RH'] == FINAL4
    assert [k for k,v in CONFIGS.items() if 'play_calls' in v and not k.startswith('FINAL5')] == ['FINAL4_K10_PC','FINAL4_K10_ATLAS','FINAL4_K10_PC2','FINAL4_K10_ATLAS_EB','FINAL4_K10_ATLAS_EB_AR','FINAL4_K10_PC7R','FINAL4_K10_PC9','FINAL4_K10_ATLAS_EB8','FINAL4_K10_PC8','FINAL4_K10_ATLAS_EB7','FINAL4_K10_PC7','FINAL4_K10_ATLAS_EB6','FINAL4_K10_PC6','FINAL4_K10_ATLAS_EB5','FINAL4_K10_PC5','FINAL4_K10_ATLAS_EB4','FINAL4_K10_PC4','FINAL4_K10_ATLAS_EB3','FINAL4_K10_PC3','FINAL4_K10_ATLAS_EB2','FINAL4_K10_ATLAS_AR']
    assert [bucket('scrim',d,2) for d in (61,60,40,20,10)] == [
        'scrim/>60/2','scrim/40-60/2','scrim/20-40/2','scrim/10-20/2','scrim/<=10/2']
    assert bucket('snap40',60,0)=='snap40'


@pytest.mark.parametrize('kind,distance', [('scrim',10),('scrim',10.1),('scrim',20),('scrim',50),('snap40',60)])
def test_call_sets(kind,distance):
    attack, defence = legal_calls(kind,distance,FLAGS)
    assert len(set(attack))==len(attack)==16
    assert {a[2] for a in attack}=={'N','M'}
    assert any(a[1]=='JET' for a in attack)==(kind=='scrim' and distance==10)
    assert len(defence)==(2 if distance<=20 else 4)
    assert legal_calls('toss',distance,FLAGS)==((),())
    assert not any(a[1].startswith(('LANE','QUICK')) for a in legal_calls(kind,distance,())[0])


def test_streams_and_ratings():
    def picks(seed,team):
        coach = RandomCoach()
        assert coach.offence_rating==coach.defence_rating==100
        rng = stream(seed,team)
        return [coach.choose(None,legal_calls('snap40',60,FLAGS)[0],rng) for _ in range(30)]
    assert picks(1,'A')==picks(1,'A')
    assert picks(1,'A')!=picks(1,'B')
    assert picks(1,'A')!=picks(2,'A')


def test_public_inputs_and_isolation():
    driver = build(1,switches=FLAGS).create()
    driver.play(2)
    atlas = driver.port.atlas
    def check(value):
        if is_dataclass(value):
            assert type(value).__name__ in ('PublicState','PublicBudget')
            for f in fields(value):
                check(getattr(value,f.name))
        elif type(value) is tuple:
            for part in value:
                check(part)
        else:
            assert type(value) in (int,float,str)
    for v in atlas.views.values():
        check(v)
        assert not v.history and len(v.on_field)==26
        assert v.budget.remaining('A')==(5,5)
        assert set(f.name for f in fields(v))==set(
            'score period clock_ms play_ms restart distance tackles possession budget frozen immune on_field history'.split())
    assert atlas.views['A'].possession==atlas.views['B'].possession
    with pytest.raises(AttributeError):
        atlas.views['A'].history=('changed',)


class Script(Coach):
    def __init__(self, mirror):
        super().__init__()
        self.mirror = mirror
        self.seen = []

    def choose(self, public_state, legal_calls, rng):
        if len(legal_calls[0])==3:
            return 'BUNCH','VERT',self.mirror
        return 'MAN','ARCHER_DEFAULT'

    def observe(self, public_state, call, result):
        self.seen.append((call,result))


def test_mirrors_and_fallback():
    driver = build(1,switches=FLAGS).create()
    port = driver.port
    a = port.atlas
    a.coaches = {'A':Script('N'),'B':Script('M')}
    driver.advance()
    first = a.pending['team']
    assert (37. in port.active_play.rails.values()) == (first=='B')
    e = port.m.e
    for team in 'AB':
        e.award(team,50.,50.,'test',fresh=True)
        a.advance(e)
        e.rb_form_restart()
        assert (37. in port.active_play.rails.values()) == (team=='B')
    assert a.mirrors=={'A':'N','B':'M'}
    assert len(a.coaches['A'].seen)==len(a.coaches['B'].seen)==2
    a.coaches['A'] = Script('invalid')
    e.award('A',50.,50.,'test',fresh=True)
    a.advance(e)
    e.rb_form_restart()
    assert a.pending['requested'][0][-1]=='invalid'
    assert a.pending['fallbacks']=={'offence':'illegal_call'}
    assert port.active_play.offense=='FREE'


def test_pending_call_and_streams_restore():
    spec = build(3,switches=FLAGS)
    driver = spec.create()
    driver.play(3)
    clone,_ = restore(capture(spec,driver))
    for d in (driver,clone):
        d.play(130)
    assert clone.port.atlas.records==driver.port.atlas.records
    assert clone.port.atlas.records
    assert clone.result()['state_hash']==driver.result()['state_hash']


def test_table_subtracts_opponent_and_retains_sign_for_defensive_call():
    def row(team,t,b,points,nxt):
        return dict(restart_id=f'1/{t}',t_ms=t,team=team,tackles=0,bucket=b,
                    offence=('BUNCH','FREE','N'),defence=('MAN','ARCHER_DEFAULT'),
                    result=dict(points=points,end_ms=t+1,next_restart=nxt))
    g = dict(game_id='fixture',status='final',invariants='passed',
             box_score=dict(possessions=[dict(team='A',start_ms=1,end_reason='score'),
                                         dict(team='B',start_ms=2,end_reason='period_end')],
                            scores=[(2,'A',4,'throw_4'),(3,'B',1,'half_goal')]),
             play_calls=[row('A',1,'a',{'A':4,'B':0},dict(team='B',kind='snap40',bucket='b')),
                         row('B',2,'b',{'A':0,'B':1},None)])
    data = league_table([g])
    assert data['epv']['a']['epv']==3
    assert all(r['mean']==0 and r['variance'] is None for r in data['rewards'])
