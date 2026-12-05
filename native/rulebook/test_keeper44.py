from math import isclose

from audit.native.keeper44.collect import measures, seed_means
from audit.native.keeper44.run import BODY, HEIGHTS, MEDIAN_HEIGHT, key, schedule, sweep_build
from audit.native.lab43.median import build as median_build


def test_keeper44_schedule_balances_side_orders_and_seeds():
    rows = list(schedule())
    assert len(rows)==len(set(map(key,rows)))==400
    for h in HEIGHTS:
        assert {(seed,order) for height,seed,order in rows if h==height} == {
            (seed,order) for seed in range(1,21) for order in range(2)}
    assert len(list(schedule(pilot=True)))==8


def test_keeper44_changes_only_keeper_body_fields():
    height = 3.6576
    original = median_build(1)
    modified = sweep_build(height,1,0)
    assert modified.config.rb333 == original.config.rb333
    for side in 'AB':
        for a,b in zip(original.rosters[side].athletes,modified.rosters[side].athletes,strict=True):
            old,new = dict(a.values),dict(b.values)
            changes = {key for key in old if old[key]!=new[key]}
            if a.role!='keeper':
                assert not changes
            else:
                assert changes==set(BODY)
                assert new['height_m']==height
                assert all(isclose(new[key]/old[key],height/MEDIAN_HEIGHT) for key in BODY[1:])
            assert a.defaults==b.defaults and a.sources==b.sources
    driver = modified.create(record=False)
    assert all(tactic is None for tactic in driver.port.tactics.values())
    for team in 'AB':
        active = [p for p in driver.port.m.s.players.values() if p.active and p.team==team]
        assert sum(p.role=='field' for p in active)==11
        keeper, = [p for p in active if p.role=='keeper']
        assert keeper.a.height==height
        assert isclose(keeper.a.mass,260.6 * height/MEDIAN_HEIGHT)


def test_keeper44_side_reversal_keeps_roster_identity():
    normal,reverse = (sweep_build(3.2,1,o) for o in (0,1))
    for a,b in (('A','B'),('B','A')):
        assert normal.rosters[a].display_team==reverse.rosters[b].display_team
        assert normal.rosters[a].athletes==reverse.rosters[b].athletes


def test_keeper44_rates_use_box_totals_and_cluster_side_orders():
    row = dict(keepers=[dict(saves=4,shots_faced=20,on_target=10,on_target_event_saves=3,
                            goals_against_by_band={'carry':2})],
               teams=[dict(points=80,possessions=150,possessions_ending_in_attempt=30,
                           shot_attempts_by_band={'under10':5,'10_to20':10,'20plus':15})])
    report = measures(row)
    assert report['Box save rate']==.2
    assert report['Box saves / on-target']==.4
    assert report['On-target event save rate']==.3
    assert report['4-point shot share']==.5
    assert seed_means({(1,0):2,(1,1):4,(2,0):8,(2,1):None})==[3,8]
