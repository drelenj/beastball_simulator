"""RB-3.49c. Fixed estimator examples, belief-only reads and live play scenes."""
from dataclasses import replace

import pytest

from audit.native.atlas.league_table import empirical_bayes
from audit.native.lab43.run import drive_scene
from audit.native.soak.run import CONTACT_SWITCHES
from native.read_handoff import PASSING_SHARE
from .adaptive import AdaptiveCoach, Posterior, load
from .atlas import Atlas
from .playbook import OFFENCE, legal_calls
from .test_rb348_read_handoff import carrier_menu, scene

FLAGS = (*CONTACT_SWITCHES, 'read_handoff', 'playbook2')


def test_known_tau_and_sampling_variance():
    # Group means -2, 0, +2. Each group's sample variance is 32/31,
    # so the mean sampling variance is 1/31. Bucket offsets cancel.
    samples = [(t, b, 'run', offset+t+err)
               for t in (-2,0,2) for b,offset in [('deep',-5.),('short',5.)]
               for err in (-1.,1.) for _ in range(8)]
    samples += [('thin','other','run',0.)]*29
    result = empirical_bayes(samples)
    assert result['groups']==3
    assert result['group_variance']==pytest.approx(4.)
    assert result['sampling_variance']==pytest.approx(1/31)
    assert result['tau2']==pytest.approx(4.-1/31)
    # 32 observations per included group, sum of squares 32*(30+26+30).
    assert result['n0']==pytest.approx((32*86/124)/(4.-1/31))


@pytest.mark.parametrize('seed,eb_team', [(1,'A'),(2,'B')])
def test_eb_split_preserves_49b_opponent_and_cells(seed,eb_team):
    cells, epv, weights = load(eb=True)
    assert (cells,epv)==load()
    atlas = Atlas(seed,('atlas_adaptive','atlas_eb','atlas_split'))
    assert all(isinstance(c,AdaptiveCoach) for c in atlas.coaches.values())
    assert atlas.coaches[eb_team].weights==weights
    assert not hasattr(atlas.coaches['B' if eb_team=='A' else 'A'],'weights')
    post = Posterior(1.,1.)
    post.update(-1.)
    for w in weights.values():
        assert post.weighted_mean(w)==(w-1)/(w+1)


def test_call_domain():
    for d in (10,20,30,40,50,60,90):
        for kind in ('scrim','snap40'):
            calls,_ = legal_calls(kind,d,FLAGS)
            old,_ = legal_calls(kind,d,FLAGS[:-1])
            extra = {c[1] for c in set(calls)-set(old)}
            assert extra==({'CROSS','FLOOD','READ'} if kind=='scrim' else {'CROSS','FLOOD'})
            assert all((('BUNCH',name,m) in calls) for m in 'NM' for name in extra)


@pytest.mark.parametrize('defender,assignment,choice', [
    ((53.,49.,-9.,0.), 'carrier','give'),
    ((53.,47.,0.,14.), 'runner','keep'),
])
def test_perfect_planned_read(defender,assignment,choice):
    v,b = scene(defender=defender)
    v = replace(v,paired_fixes=FLAGS,play_directive=('READ_EXCHANGE','A1',()))
    assert dict(v.registry_ratings)['playmaking']==1.
    options,record = carrier_menu(v,b)
    read = record['planned_read']
    assert read['assignment']==assignment and read['choice']==choice
    assert set(options)=={'play:READ_KEEP','play:READ_GIVE'}
    assert record['read_handoff']['path']=='planned'


def staged(name, mirror, defence='MAN'):
    _,driver = drive_scene('R-50',name,defence,mirror,1,switches=FLAGS)
    driver.play(55)
    events = driver.port.m.e.log
    assert not any(r['event']=='snap_violation' for r in events)
    assert any(r['event']=='control' for r in events)
    return events


@pytest.mark.parametrize('mirror','NM')
def test_planned_mesh_in_stride(mirror):
    events = staged('READ',mirror)
    def one(name):
        return next(r for r in events if r['event']==name)
    meet = one('planned_meet')['data']
    assert meet['relative_share'] >= PASSING_SHARE
    assert meet['forward_mps'] > 0
    assert one('planned_mesh')['t_ms'] < meet['secure_ms']
    assert one('planned_read')['t_ms']==meet['scheduled_read_ms']
    assert one('planned_read')['data']['runner']==meet['runner']
    assert one('handoff_start')['data']['kind']==one('handoff_complete')['data']['kind']=='planned'
    assert one('handoff_complete')['data']['catch_speed_mps'] > 0


@pytest.mark.parametrize('name,n,defence',[('CROSS',4,'MAN'),('FLOOD',3,'FREE')])
@pytest.mark.parametrize('mirror','NM')
def test_proposals_run_through_prism(name,n,defence,mirror):
    events = staged(name,mirror,defence)
    assert OFFENCE[name].codex_proposed
    routes = {r['data']['player'] for r in events if r['event']=='play_directive_decision'
              and r['data']['job']=='QUICK_ROUTE' and r['data']['chosen']}
    assert len(routes)==n
