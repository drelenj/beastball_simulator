"""VALUE outcome telemetry, calibration, and consumer checks."""
from dataclasses import replace
from hashlib import sha256
import json
from math import isclose

import pytest

from audit.native.value.calibration import complete_release_heights, fit_stage, report
from audit.native.value.outcomes import join
from native import cognition
from native.outcome_models import FEATURES, LABELS, Logistic
from native.value_carrier import CarrierValues
from .test_rb347_value import scene


def event(i, name, mode='passed', carrier=None, **data):
    return dict(id=i, event=name, data=data, t_ms=i*25, carrier=carrier, ball_mode=mode)


@pytest.mark.parametrize('player,deflect,ground,expected', [
    ('A:target', False, False, 'caught_target'),
    ('A:other', False, False, 'caught_teammate'),
    ('B:other', False, False, 'intercepted'),
    ('A:target', True, False, 'loose_own'),
    ('B:other', False, True, 'loose_opponent'),
    (None, False, False, 'out_of_bounds'),
])
def test_pass_outcomes_link_to_the_deciding_athlete(player,deflect,ground,expected):
    events = [event(1,'release',kind='pass',player='A:1',target='A:target')]
    if deflect:
        events.append(event(2,'touch',player='A:target'))
    events.append(event(3,'control',player=player) if player else event(3,'boundary'))
    forecast = dict(pass_ignored=None, move='pass') | {'pass': {'features': {'lane_margin': 1.}}}
    observed = join(events,[(0,'A:1','pass','A:target','i',forecast)],{3} if ground else set())
    assert observed['pass_'][0]['outcome'] == expected
    assert observed['pass_'][0]['decision_id'] == 'i'
    assert observed['pass_'][0]['forecast'] == forecast['pass']


def test_handoff_and_contact_are_separate_witnesses():
    events = [
        event(1,'c3_hold_start','carried','A:1',actor='B:1',target='A:1'),
        event(2,'strip','loose',actor='B:1',target='A:1'),
        event(3,'control','carried','A:1',player='A:1'),
        event(4,'handoff_fumble','loose',giver='A:1',receiver='A:2'),
        event(5,'control','carried','B:2',player='B:2'),
    ]
    forecasts = [
        (0,'A:1','carry',None,'carry',{'contact': {'features': {}},'move':'brace'}),
        (3,'A:1','handoff','A:2','exchange',{'handoff': {'features': {}},'move':'handoff'}),
    ]
    captured = join(events,forecasts,set())
    assert captured['contact'][0]['outcome'] == 'strip'
    assert captured['contact'][0]['move'] == 'brace'
    assert captured['handoff'][0]['outcome'] == 'loose_opponent'
    assert captured['handoff'][0]['decision_id'] == 'exchange'


@pytest.mark.parametrize('committed,expected', [(True, 'strip'), (False, 'fumble')])
def test_forced_release_in_contact_uses_committed_strip(committed, expected):
    events = [
        event(1, 'c3_hold_start', 'carried', 'A:1', actor='B:1', target='A:1'),
        event(2, 'c3_strip_in_wind_up', 'carried', 'A:1', actor='B:1', target='A:1'),
        event(3, 'release', 'loose', player='A:1', kind='loose', forced=True),
    ]
    if committed:
        events.append(dict(event(4, 'strip', 'loose', actor='B:1', target='A:1'), t_ms=75))
    episodes = join(events, [], set())['contact']
    assert [r['outcome'] for r in episodes] == [expected]


def test_pre_height_records_use_the_original_workbook(tmp_path):
    from openpyxl import Workbook

    book = tmp_path/'training.xlsx'
    source = Workbook()
    sheet = source.active
    sheet.title = 'All 712 Players'
    sheet.append(['Player ID', 'Height (m)'])
    sheet.append(['test-player', 2.4])
    source.save(book)
    features = {'height_m': 1.6}
    row = dict(athlete='B:test-player', forecast=dict(features=features))
    game = dict(workbook_sha256='wrong', outcome_moments=dict(pass_=[row]))
    with pytest.raises(ValueError, match='original ratings workbook'):
        complete_release_heights([game], book)
    game['workbook_sha256'] = sha256(book.read_bytes()).hexdigest()
    complete_release_heights([game], book)
    assert features == {'height_m': 1.6, 'release_height_m': .62*2.4}


def test_deterministic_logistic_and_decile_accounting():
    def row(i):
        features = {name: .7 for name, _ in FEATURES['pass']}
        features['lane_margin'] = i
        outcome = 'intercepted' if i < 10 else 'caught_target'
        return dict(forecast=dict(features=features),outcome=outcome)

    rows = [row(i) for i in range(20)] * 3
    fitted = fit_stage('pass',rows)
    assert json.dumps(fitted,sort_keys=True) == json.dumps(fit_stage('pass',rows),sort_keys=True)
    model=Logistic('pass',fitted['means'],fitted['scales'],fitted['coefficients'])
    odds=lambda r: model.predict(r['forecast']['features'])
    assert isclose(sum(odds(rows[0]).values()),1.)
    assert odds(rows[0])['intercepted'] > odds(rows[19])['intercepted']
    assert odds(rows[19])['caught_target'] > odds(rows[0])['caught_target']
    cal=report({'pass':rows},lambda _,r:odds(r))['pass']
    assert sum(cell['n'] for cell in cal['metrics']['intercepted']['deciles']) == len(rows)
    assert cal['brier'] > 0.


def test_points_use_the_projected_alternate_catcher_and_boundary():
    view, belief, table = scene(1.)
    alt = cognition.Track('A2','A','field',58.,50.,1.,0.,view.delivered_ms)

    class Pinned:
        def __init__(self,outcome):
            self.outcome = outcome

        def predict(self,kind,features):
            return {label: float(label == self.outcome) for label in LABELS[kind]}

    aim = (50.,56.)
    as_target = CarrierValues(replace(table,models=Pinned('caught_target')),view,(*belief.tracks,alt))
    as_teammate = CarrierValues(replace(table,models=Pinned('caught_teammate')),view,(*belief.tracks,alt))
    boundary = CarrierValues(replace(table,models=Pinned('out_of_bounds')),view,(*belief.tracks,alt))
    assert as_teammate.transfer('A1',aim) > as_target.transfer('A1',aim) > 0
    assert boundary.boundary_spot(aim)[0] == (50.,100.)
    assert boundary.transfer('A1',aim) < 0
