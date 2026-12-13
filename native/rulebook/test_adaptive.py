import json
from math import isclose
from types import SimpleNamespace

import pytest

from audit.native.atlas.league_table import matchups
from audit.native.lab43.median import build
from audit.native.soak.run import CONTACT_SWITCHES
from native.oracle.snapshot import capture, restore
from .adaptive import AdaptiveCoach, Posterior, load
from .atlas import Atlas, RandomCoach, stream
from .playbook import legal_calls

FLAGS = (*CONTACT_SWITCHES,'read_handoff','play_calls','atlas_adaptive')
O = ('BUNCH','VERT')
P = ('BUNCH','FREE')
D = ('MAN','ARCHER_DEFAULT')
E = ('FREE','ARCHER_DEFAULT')
B = 'scrim/40-60/0'


def test_posterior_and_observation_variance():
    p = Posterior(.4,1.5)
    p.update(1.)
    p.update(-.5)
    assert p.mean==pytest.approx(2.5/7)
    assert p.n==2
    assert p.draw(SimpleNamespace(gauss=lambda m,s:s**2))==pytest.approx(1.5/7)


def test_partial_pooling_and_unobserved_cross():
    xs = {(B,O,D):[1.],(B,P,E):[-1.,1.],(B[:-1]+'1',O,D):[2.]}
    rows = matchups(xs)
    assert len(rows)==8
    empty = next(x for x in rows if x['bucket']==B and x['offence']==O and x['defence']==E)
    assert empty['n']==0 and empty['mean'] is None
    assert empty['prior']==empty['independent']
    assert all(x['observation_variance']>0 for x in rows)


def test_call_domain_and_prior_coverage():
    cells,epv = load()
    assert len(cells)==416
    for b,o,d in cells:
        kind = b.split('/')[0]
        distance = 60 if kind=='snap40' else {'>60':70,'40-60':50,'20-40':30,
                                             '10-20':15,'<=10':10}[b.split('/')[1]]
        a,z = legal_calls(kind,distance,FLAGS)
        assert b in epv and o+('M',) in a and d in z and cells[b,o,d][1]>0


def test_synthetic_bandit_and_team_streams():
    def trial(team):
        coach = AdaptiveCoach({(B,a,D):(0.,1.) for a in (O,P)})
        rng = stream(12,team)
        calls = tuple(a+(side,) for a in (O,P) for side in 'NM')
        # No engine objects, ratings, or private sources are available.
        public = SimpleNamespace(restart='scrim',distance=50,tackles=0)
        chosen = []
        for _ in range(400):
            pick = coach.choose(public,calls,rng)
            chosen.append(pick)
            coach.observe(public,pick,dict(cell=(B,pick[:2],D),reward=1 if pick[:2]==O else -1))
        return chosen
    a = trial('A')
    assert a==trial('A') and a!=trial('B')
    assert sum(c[:2]==O for c in a[-100:])>=95
    assert {c[2] for c in a}=={'M','N'}


def test_scripted_scouting_no_local_double_count():
    coach = AdaptiveCoach({(b,O,d):(0.,1.) for b in (B,B[:-1]+'1','snap40') for d in (D,E)})
    for b,d in [(B,D)]*3+[(B,E),(B[:-1]+'1',E),('snap40',E)]:
        coach.observe(None,O+('N',),dict(cell=(b,O,d),reward=1.))
    assert coach.concentration(B,'defence',(D,E))==pytest.approx({D:4.,E:2.+2/3})
    assert coach.counts[B,'defence',D]==3
    assert coach.concentration(B,'offence',(O,P))=={O:1.,P:1.}
    assert coach.cells[B,O,D].n==3


def test_defence_sign_and_uniform_prior_comparator():
    coach = AdaptiveCoach({(B,O,D):(2.,0.),(B,O,E):(-1.,0.)})
    assert coach.choose(SimpleNamespace(restart='scrim',distance=50,tackles=0),
                        (D,E),stream(10,'A'))==E
    assert not coach.last['differed']
    assert coach.last['values']['FREE/ARCHER_DEFAULT']==1.


@pytest.mark.parametrize('seed,adaptive',[(1,'A'),(2,'B')])
def test_split_is_by_seed_and_no_memory_shared(seed,adaptive):
    a = Atlas(seed,(*FLAGS,'atlas_split'))
    assert isinstance(a.coaches[adaptive],AdaptiveCoach)
    assert isinstance(a.coaches['B' if adaptive=='A' else 'A'],RandomCoach)
    assert a.coaches[adaptive].counts=={}


def test_public_boundary_and_snapshot():
    spec = build(1,switches=FLAGS)
    driver = spec.create()
    driver.play(20)
    clone,_ = restore(capture(spec,driver))
    for d in (driver,clone):
        d.play(350)
        a = d.port.atlas
        assert a.records and a.history
        for view in a.views.values():
            assert not any(hasattr(view,x) for x in ('players','engine','port','beliefs','ratings'))
            assert all('coaching' not in json.loads(r) for r in view.history)
        for team,c in a.coaches.items():
            assert set(vars(c))=={'cells','counts','last','offence_rating','defence_rating'}
            assert c.counts.total()==len(a.records)-int(bool(a.deferred))
            assert isclose(sum(c.last['opponent_mix'].values()),1.)
            assert all('coaching' not in json.loads(r) for r in a.history)
    assert driver.port.atlas.records==clone.port.atlas.records
    assert driver.result()['state_hash']==clone.result()['state_hash']
