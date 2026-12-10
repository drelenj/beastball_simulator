"""Belief-only carrier preferences and read-only possession observations."""
from dataclasses import fields, replace
import gzip
from hashlib import sha256
import json
import pickle
from types import MappingProxyType, SimpleNamespace

import pytest

from audit.native.value.fit import fit
from audit.native.value.moments import ValueMoments
from native import cognition, prism_lab
from native.possession_values import PossessionValues, read_values
from native.value_carrier import CarrierValues
from .port import RulebookView


def scene(rating, *, pressured=False):
    view, belief, _, _ = prism_lab.scene(1, 'playmaking', rating)
    mate = cognition.Track('A1', 'A', 'field', 50., 51. if pressured else 56., 0., 0., 1000)
    other = (cognition.Track('B1', 'B', 'field', 51., 52., 0., 0., 1000),) if pressured else ()
    view = replace(view, x=50., y=50., body=replace(view.body, x=50., y=50., vx=0.),
                   signals=replace(view.signals, possession_ms=30_000), core_entropy='value-lab')
    view = RulebookView(**{f.name: getattr(view, f.name) for f in fields(view)},
                        rb3_handoff_block_enabled=True, paired_fixes=('value_carrier',),
                        ladder_data=(400, 7, ((10, 2), (20, 3), (None, 4)), 3., (('A1', .7),), .43))
    belief = replace(belief, tracks=(mate, *other))
    # Conservative fixture: 1 point at the current spot, 1.5 in the next nearer distance bin.
    table = PossessionValues('fixture', MappingProxyType({'4:0': (30, 1.5), '5:0': (30, 1.)}), 1.)
    return view, belief, table


@pytest.mark.parametrize('rating', [1., .7])
def test_carrier_prefers_open_run_over_sideways_pass(rating):
    view, belief, table = scene(rating)
    values = CarrierValues(table, view, belief.tracks)
    carry = values.carry((65., 50.))
    sideways = values.transfer('A1', (50., 56.))
    intent, record = cognition.decide(view, belief, possession_values=table)
    options = {row[0]: row[2] for row in record['core_menus'][0]['options']}
    assert carry > sideways
    assert options['carry:'] > options['pass:A1']
    if rating == 1.:
        assert intent.kind == 'carry'
    print(f'rating {rating:.2f} open carry={options["carry:"]:.6f} pass={options["pass:A1"]:.6f} chosen={intent.kind}')


@pytest.mark.parametrize('rating', [1., .7])
def test_equal_pressure_handoff_values_below_keep(rating):
    view, belief, table = scene(rating, pressured=True)
    intent, record = cognition.decide(view, belief, possession_values=table)
    options = {row[0]: row[2] for row in record['core_menus'][0]['options']}
    assert options['handoff:A1'] < options['retain:']
    if rating == 1.:
        assert intent.kind != 'handoff'
    print(f'rating {rating:.2f} pressured hold={options["retain:"]:.6f} handoff={options["handoff:A1"]:.6f} chosen={intent.kind}')
    _, protected = cognition.decide(replace(view, handed_by=('A1', 10)), belief, possession_values=table)
    assert 'handoff:A1' not in {row[0] for row in protected['core_menus'][0]['options']}


def test_observer_uses_scores_at_possession_change_and_time_of_moment():
    s = SimpleNamespace(owner='A', ball=SimpleNamespace(x=82., y=55.), score={'A': 0, 'B': 0},
                        players={'B1': SimpleNamespace(team='B', active=True, x=83., y=55.)},
                        tackle_count=1, possession_ms=9300, live_ms=1234, attack_goal=lambda team: 100.)
    tracker = SimpleNamespace(pp='A')
    changes = []
    engine = SimpleNamespace(s=s, possession=tracker, emit=lambda *a, **kw: changes.append(a),
                             native_sync=lambda: setattr(tracker, 'pp', s.owner))
    observer = ValueMoments(engine)
    engine.emit('control', 'test')
    engine.emit('release', 'test', kind='pass')
    s.score['A'] += 3
    s.owner = 'B'
    engine.native_sync()
    s.score['A'] += 4
    rows = observer.finish()
    assert [row['points'] for row in rows] == [3, 3]
    assert rows[0] == dict(event='control', live_ms=1234, team='A', distance_m=18.682, lateral_m=5.,
                           tackle_count=1, clock_ms=9300, nearest_opponent_m=1., points=3)
    assert changes == [('control', 'test'), ('release', 'test')]


def test_fit_and_preloaded_table(tmp_path):
    row = dict(game_id='one', status='final', invariants='passed', config='FINAL3_K10',
               trace_hash='trace', state_hash='state', config_digest='config', workbook_sha256='book',
               value_moments=[dict(distance_m=15., lateral_m=5., tackle_count=0,
                                   clock_ms=11_000, nearest_opponent_m=4., points=points)
                              for points in (0, 2) * 16])
    source = tmp_path / 'one.json.gz'
    source.write_bytes(gzip.compress(json.dumps(row).encode(), mtime=0))
    result = fit([source], ['one'])
    assert result == fit([source], ['one'])
    assert result['cells']['1:0:0:0:0']['mean'] == 1.
    artifact = tmp_path / 'table.json'
    data = json.dumps(result, sort_keys=True).encode()
    artifact.write_bytes(data)
    with pytest.raises(ValueError, match='hash mismatch'):
        read_values(str(artifact), 'wrong')
    model = read_values(str(artifact), sha256(data).hexdigest())
    artifact.unlink()
    model = pickle.loads(pickle.dumps(model))
    assert model.value(15., 20., 0, 1000, 1.) == 1.  # Backs off through lateral.
    assert model.value(15., 20., 3, 1000, 1.) == 0.
    assert model.value(15., 20., 0, 0, 1.) == 0.


def test_retain_debits_personal_decision_interval_and_carry_advances():
    view, belief, table = scene(1.)
    view = replace(view, individual_ratings=(('reaction', .8),), core_decision_ms=300,
                   signals=replace(view.signals, possession_ms=10_100))
    table = replace(table, cells=MappingProxyType(dict(table.cells) | {'5:0:0:1:0': (30, .5)}))
    values = CarrierValues(table, view, belief.tracks)
    assert values.horizon == pytest.approx(.288)
    assert values.retain() < values.at(values.start)
    assert values.carry((65., 50.)) > values.retain()
    assert values.carry((view.x + .0004, view.y - .0004), 'brace') == values.retain()


def test_contact_carry_blends_remaining_upright_and_tackled():
    view, belief, table = scene(1., pressured=True)
    opponent = replace(belief.tracks[-1], x=51., y=50.)
    table = replace(table, tackle_rate=.35, cells=MappingProxyType(
        dict(table.cells) | {'5:1': (30, .2), '4:1': (30, .2)}))
    values = CarrierValues(table, view, (opponent,))
    end, time, path = values.run((65., 50.))
    probability, spot, elapsed, first = values.encounter(time, path)
    assert first is opponent and probability > 0
    no_contact = values.at(end, time)
    tackled_contact = (1 - probability) * no_contact + probability * values.at(
        spot, elapsed, pressure=0., next_tackle=True)
    assert tackled_contact < values.carry((65., 50.)) < no_contact


def test_carrier_menu_provenance_applies_to_lane_contact_and_jet(monkeypatch):
    from native import play_options, prism_core

    view, belief, table = scene(1., pressured=True)
    belief = replace(belief, tracks=(belief.tracks[0], replace(belief.tracks[-1], y=50.)))
    view = replace(view, paired_fixes=('value_carrier', 'contact_layer'),
                   play_directive=('JET_EXCHANGE', 'A1', (51., 50.)))
    intent = cognition.ActionIntent('i', 'd', 'A0', 'carry', None, (58., 51.), None, None, 1000)
    legacy = [prism_core.Option(intent, 999., 'playmaking', 'carry_lane_gap'),
              prism_core.Option(replace(intent, kind='pass', target='A1', aim=(50., 56.),
                                        technique='quick_led'), 999., 'playmaking', 'play:QUICK:A1'),
              prism_core.Option(replace(intent, kind='handoff', target='A1', aim=None,
                                        technique='jet_handoff'), 999., 'playmaking', 'play:JET_EXCHANGE')]
    for name, option in zip(('lane_reading_option', 'quick_pass_option', 'jet_exchange_option'), legacy):
        monkeypatch.setattr(play_options, name, lambda *args, option=option: option)
    _, record = cognition.decide(view, belief, possession_values=table)
    menu = record['core_menus'][0]
    labels = {option[0] for option in menu['options']}
    assert all(option.label in labels for option in legacy)
    assert any(label.startswith('contact:') for label in labels)
    assert menu['scales'] == ['points'] * len(menu['options'])
    assert max(option[2] for option in menu['options']) < 7.


def test_loose_outcome_uses_pinned_recovery_and_both_possession_values():
    view, belief, table = scene(1.)
    table = replace(table, loose_bands=((5, .8),), loose_rate=.2)
    values = CarrierValues(table, view, belief.tracks)
    assert values.loose((50., 50.), .2) == pytest.approx(.8 - .2)
    assert values.loose((45., 50.), .2) == pytest.approx(.8 - .2 * 1.5)


def test_outcome_fitter_links_contacts_and_grounded_passes():
    from audit.native.value.fit_outcomes import contacts, fit, recoveries

    def event(id_, name, now, **data):
        return dict(id=id_, event=name, t_ms=now, ball_mode='passed', ball=[55., 50., .1], data=data)

    events = [
        event(1, 'c3_collision', 0, a='B:1', b='A:2', carrier='A:2'),
        event(2, 'c3_hold_start', 100, actor='B:1', target='A:2'),
        event(3, 'c3_hold_end', 460, actor='B:1', target='A:2'),
        event(4, 'tackle_count', 460, actor='B:1', target='A:2'),
        event(5, 'release', 800, kind='pass', player='A:2'),
        event(6, 'control', 1100, player='A:3'),
        event(7, 'handoff_fumble', 1200, giver='A:3'),
        event(8, 'boundary', 1450),
        event(9, 'release', 1500, kind='pass', player='A:2'),
        event(10, 'control', 1700, player='B:1'),
    ]
    contact = contacts(events)
    loose = recoveries(events, {'A': 0, 'B': 100}, {'6': (60., 50.)})
    result = fit([dict(game_id='sample', contacts=contact)], [dict(game_id='sample', loose=loose)])
    assert result['contact'] == dict(success=1, n=1, rate=1.)
    assert result['loose']['pooled'] == dict(success=1, n=2, rate=.5)
    assert result['loose']['no_live_recovery'] == 1
    assert result['loose']['bands']['4']['rate'] == .5
